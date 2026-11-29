from typing import Any

from rest_framework.permissions import (
    SAFE_METHODS,
    BasePermission,
)
from rest_framework.request import Request as DRFRequest

from apps.blog.models import Post


class IsPostAuthorOrStaff(BasePermission):
    """Permission for modifying Post instances."""

    message = (
        "You do not have permission to modify this post."
    )

    def has_object_permission(
        self,
        request: DRFRequest,
        view: Any,
        obj: Post,
    ) -> bool:
        """Check post ownership and staff permissions."""

        if request.method in SAFE_METHODS:
            return True

        user = request.user

        if not user or not user.is_authenticated:
            return False

        if request.method == "DELETE":
            return bool(
                obj.author_id == user.pk
                or user.is_staff
            )

        return bool(
            obj.author_id == user.pk
        )
        