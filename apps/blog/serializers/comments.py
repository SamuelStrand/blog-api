from rest_framework.serializers import ModelSerializer

from apps.auths.serializers import (
    CustomUserBriefSerializer,
)
from apps.blog.models import Comment


class CommentBaseSerializer(ModelSerializer):
    """Base serializer for Comment model."""

    class Meta:
        """Meta data of the Serializer."""

        model = Comment
        fields = "__all__"


class CommentDetailSerializer(CommentBaseSerializer):
    """Serializer for displaying Comment instances."""

    author = CustomUserBriefSerializer(
        read_only=True,
    )

    class Meta(CommentBaseSerializer.Meta):
        """Meta data of the Serializer."""

        fields = (
            "id",
            "author",
            "body",
            "created_at",
        )


class CommentCreateSerializer(CommentBaseSerializer):
    """Serializer for creating Comment instances."""

    class Meta(CommentBaseSerializer.Meta):
        """Meta data of the Serializer."""

        fields = (
            "body",
        )
        