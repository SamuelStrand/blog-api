from rest_framework.serializers import ModelSerializer

from apps.blog.models import Category


class CategorySerializer(ModelSerializer):
    """Serializer for Category model."""

    class Meta:
        """Meta data of the Serializer."""

        model = Category

        fields = (
            "id",
            "name",
            "slug",
        )