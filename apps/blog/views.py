from typing import Any

from django.db import transaction
from django.db.models import Count, QuerySet
from rest_framework.decorators import action
from rest_framework.permissions import (
    SAFE_METHODS,
    AllowAny,
    IsAuthenticated,
)
from rest_framework.request import Request as DRFRequest
from rest_framework.response import Response as DRFResponse
from rest_framework.status import (
    HTTP_201_CREATED,
    HTTP_204_NO_CONTENT,
)
from rest_framework.viewsets import ViewSet

from apps.abstracts.mixins import (
    CachedListMixin,
    DRFResponseMixin,
)
from apps.blog.mixins import PostLookupMixin
from apps.blog.models import (
    Category,
    Comment,
    Post,
    Tag,
)
from apps.blog.pagination import PostPagination
from apps.blog.permissions import IsPostAuthorOrStaff
from apps.blog.serializers.categories import (
    CategorySerializer,
)
from apps.blog.serializers.comments import (
    CommentCreateSerializer,
    CommentDetailSerializer,
)
from apps.blog.serializers.posts import (
    PostDetailSerializer,
    PostListSerializer,
    PostWriteSerializer,
)
from apps.blog.serializers.tags import TagSerializer
from apps.blog.tasks import send_new_comment_email

CATEGORY_CACHE_KEY = "categories"
TAG_CACHE_KEY = "tags"


class CategoryViewSet(CachedListMixin, ViewSet):
    """ViewSet for handling Category instances."""

    permission_classes = (AllowAny,)

    def list(
        self,
        request: DRFRequest,
        *args: Any,
        **kwargs: Any,
    ) -> DRFResponse:
        """Return categories ordered by name."""

        categories: QuerySet[Category] = (
            Category.objects.order_by("name")
        )

        return self.get_cached_list(
            request=request,
            queryset=categories,
            serializer_class=CategorySerializer,
            cache_key=CATEGORY_CACHE_KEY,
        )


class TagViewSet(CachedListMixin, ViewSet):
    """ViewSet for handling Tag instances."""

    permission_classes = (AllowAny,)

    def list(
        self,
        request: DRFRequest,
        *args: Any,
        **kwargs: Any,
    ) -> DRFResponse:
        """Return tags ordered by name."""

        tags: QuerySet[Tag] = (
            Tag.objects.order_by("name")
        )

        return self.get_cached_list(
            request=request,
            queryset=tags,
            serializer_class=TagSerializer,
            cache_key=TAG_CACHE_KEY,
        )


class PostViewSet(
    PostLookupMixin,
    DRFResponseMixin,
    ViewSet,
):
    """ViewSet for handling Post instances."""

    permission_classes = (
        IsAuthenticated,
        IsPostAuthorOrStaff,
    )

    def get_permissions(self) -> list:
        """Allow public access to reading endpoints."""

        public_action: bool = self.action in (
            "list",
            "retrieve",
        )

        public_comments: bool = (
            self.action == "comments"
            and self.request.method in SAFE_METHODS
        )

        if public_action or public_comments:
            return [AllowAny()]

        return super().get_permissions()

    def get_queryset(self) -> QuerySet[Post]:
        """Return optimized Post queryset."""

        return (
            Post.objects.select_related(
                "author",
                "category",
            ).prefetch_related(
                "tags",
            ).annotate(
                comments_count=Count(
                    "comment",
                    distinct=True,
                ),
            )
        )

    def list(
        self,
        request: DRFRequest,
        *args: Any,
        **kwargs: Any,
    ) -> DRFResponse:
        """Return paginated published posts."""

        posts: QuerySet[Post] = (
            self.get_queryset().filter(
                status=Post.StatusType.PUBLISHED,
            )
        )

        category_slug: str | None = (
            request.query_params.get("category")
        )

        if category_slug:
            posts = posts.filter(
                category__slug=category_slug,
            )

        posts = posts.order_by(
            "-created_at",
            "-pk",
        )

        return self.get_drf_response(
            request=request,
            data=posts,
            serializer_class=PostListSerializer,
            many=True,
            paginator=PostPagination(),
        )

    def retrieve(
        self,
        request: DRFRequest,
        pk: str | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> DRFResponse:
        """Retrieve a specific Post instance."""

        post: Post = self.get_post_or_404(
            request=request,
            pk=pk,
        )

        return self.get_drf_response(
            request=request,
            data=post,
            serializer_class=PostDetailSerializer,
        )

    def create(
        self,
        request: DRFRequest,
        *args: Any,
        **kwargs: Any,
    ) -> DRFResponse:
        """Create a new Post instance."""

        serializer = self.get_valid_serializer(
            request=request,
            serializer_class=PostWriteSerializer,
        )

        post: Post = serializer.save(
            author=request.user,
        )

        post = self.get_queryset().get(
            pk=post.pk,
        )

        return self.get_drf_response(
            request=request,
            data=post,
            serializer_class=PostDetailSerializer,
            status_code=HTTP_201_CREATED,
        )

    def partial_update(
        self,
        request: DRFRequest,
        pk: str | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> DRFResponse:
        """Partially update a Post instance."""

        post: Post = self.get_post_or_404(
            request=request,
            pk=pk,
        )

        self.check_object_permissions(
            request=request,
            obj=post,
        )

        serializer = self.get_valid_serializer(
            request=request,
            serializer_class=PostWriteSerializer,
            instance=post,
        )

        serializer.save()

        post = self.get_queryset().get(
            pk=post.pk,
        )

        return self.get_drf_response(
            request=request,
            data=post,
            serializer_class=PostDetailSerializer,
        )

    def destroy(
        self,
        request: DRFRequest,
        pk: str | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> DRFResponse:
        """Delete a specific Post instance."""

        post: Post = self.get_post_or_404(
            request=request,
            pk=pk,
        )

        self.check_object_permissions(
            request=request,
            obj=post,
        )

        post.delete()

        return DRFResponse(
            status=HTTP_204_NO_CONTENT,
        )

    @action(
        methods=("GET", "POST"),
        detail=True,
        url_path="comments",
        url_name="comments",
    )
    def comments(
        self,
        request: DRFRequest,
        pk: str | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> DRFResponse:
        """Retrieve or create comments for a post."""

        post: Post = self.get_post_or_404(
            request=request,
            pk=pk,
            published_only=True,
        )

        if request.method in SAFE_METHODS:
            comments: QuerySet[Comment] = (
                Comment.objects.filter(
                    post=post,
                ).select_related(
                    "author",
                ).order_by(
                    "created_at",
                    "pk",
                )
            )

            return self.get_drf_response(
                request=request,
                data=comments,
                serializer_class=CommentDetailSerializer,
                many=True,
            )

        serializer = self.get_valid_serializer(
            request=request,
            serializer_class=CommentCreateSerializer,
        )

        comment: Comment = serializer.save(
            post=post,
            author=request.user,
        )

        if comment.author_id != post.author_id:
            transaction.on_commit(
                lambda: send_new_comment_email.delay(
                    comment.pk
                )
            )

        return self.get_drf_response(
            request=request,
            data=comment,
            serializer_class=CommentDetailSerializer,
            status_code=HTTP_201_CREATED,
        )