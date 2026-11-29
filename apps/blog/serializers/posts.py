from typing import Any

from django.db import IntegrityError, transaction
from rest_framework.serializers import (
    IntegerField,
    ModelSerializer,
    ValidationError,
)

from apps.auths.serializers import (
    CustomUserBriefSerializer,
)
from apps.blog.models import Post
from apps.blog.serializers.categories import (
    CategorySerializer,
)
from apps.blog.serializers.tags import TagSerializer
from apps.blog.utils import get_unique_post_slug


class PostBaseSerializer(ModelSerializer):
    """Base serializer for Post model."""

    class Meta:
        """Meta data of the Serializer."""

        model = Post
        fields = "__all__"


class PostListSerializer(PostBaseSerializer):
    """Serializer for listing Post instances."""

    author = CustomUserBriefSerializer(
        read_only=True,
    )

    category = CategorySerializer(
        read_only=True,
    )

    tags = TagSerializer(
        many=True,
        read_only=True,
    )

    comments_count = IntegerField(
        read_only=True,
    )

    class Meta(PostBaseSerializer.Meta):
        """Meta data of the Serializer."""

        fields = (
            "id",
            "title",
            "slug",
            "author",
            "category",
            "tags",
            "comments_count",
            "created_at",
        )


class PostDetailSerializer(PostListSerializer):
    """Serializer for displaying Post details."""

    class Meta(PostListSerializer.Meta):
        """Meta data of the Serializer."""

        fields = PostListSerializer.Meta.fields + (
            "body",
            "updated_at",
        )


class PostWriteSerializer(PostBaseSerializer):
    """Serializer for creating and updating posts."""

    class Meta(PostBaseSerializer.Meta):
        """Meta data of the Serializer."""

        fields = (
            "title",
            "body",
            "category",
            "tags",
            "status",
        )

    def create(
        self,
        validated_data: dict[str, Any],
    ) -> Post:
        """Create a post with a unique slug."""

        tags = validated_data.pop("tags", [])

        title: str = validated_data["title"]

        slug: str = get_unique_post_slug(title)

        try:
            with transaction.atomic():
                post: Post = Post.objects.create(
                    slug=slug,
                    **validated_data,
                )

                post.tags.set(tags)

        except IntegrityError as exc:
            raise ValidationError(
                "Could not create the post. Please try again."
            ) from exc

        return post