from django.shortcuts import get_object_or_404
from rest_framework.exceptions import NotFound
from rest_framework.request import Request as DRFRequest

from apps.blog.models import Post

MAX_POST_ID = 9223372036854775807


class PostLookupMixin:
    """Mixin for retrieving Post instances."""

    def get_post_or_404(
        self,
        request: DRFRequest,
        pk: str | None,
        published_only: bool = False,
    ) -> Post:
        """Find a post and check draft visibility."""

        if (
            not pk
            or not pk.isascii()
            or not pk.isdigit()
            or len(pk) > len(str(MAX_POST_ID))
        ):
            raise NotFound("Post not found.")

        post_id: int = int(pk)

        if post_id > MAX_POST_ID:
            raise NotFound("Post not found.")

        post: Post = get_object_or_404(
            self.get_queryset(),
            pk=post_id,
        )

        if post.status != Post.StatusType.PUBLISHED:
            if published_only:
                raise NotFound("Post not found.")

            if not request.user.is_authenticated:
                raise NotFound("Post not found.")

            if post.author_id != request.user.pk:
                raise NotFound("Post not found.")

        return post
        