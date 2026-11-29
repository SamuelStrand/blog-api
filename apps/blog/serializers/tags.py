from rest_framework.serializers import ModelSerializer

from apps.blog.models import Tag


class TagSerializer(ModelSerializer):
    """Serializer for Tag model."""

    class Meta:
        """Meta data of the Serializer."""

        model = Tag

        fields = (
            "id",
            "name",
            "slug",
        )