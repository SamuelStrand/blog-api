from typing import Any

from django.contrib.auth.password_validation import (
    validate_password,
)
from django.core.exceptions import (
    ValidationError as DjangoValidationError,
)
from django.db import IntegrityError, transaction
from rest_framework.serializers import (
    CharField,
    ModelSerializer,
    Serializer,
    ValidationError,
)

from apps.auths.models import CustomUser


class CustomUserBaseSerializer(ModelSerializer):
    """Base serializer for CustomUser model."""

    class Meta:
        """Meta data of the Serializer."""

        model = CustomUser
        fields = "__all__"


class CustomUserDetailSerializer(CustomUserBaseSerializer):
    """Serializer for displaying user details."""

    class Meta(CustomUserBaseSerializer.Meta):
        """Meta data of the Serializer."""

        fields = (
            "id",
            "email",
            "first_name",
            "last_name",
        )

        read_only_fields = fields


class CustomUserBriefSerializer(CustomUserBaseSerializer):
    """Serializer for displaying nested users."""

    class Meta(CustomUserBaseSerializer.Meta):
        """Meta data of the Serializer."""

        fields = (
            "id",
            "first_name",
            "last_name",
        )

        read_only_fields = fields


class CustomUserCreateSerializer(CustomUserBaseSerializer):
    """Serializer for creating CustomUser instances."""

    class Meta(CustomUserBaseSerializer.Meta):
        """Meta data of the Serializer."""

        fields = (
            "email",
            "first_name",
            "last_name",
            "password",
        )

        extra_kwargs = {
            "email": {
                "validators": [],
            },
            "password": {
                "write_only": True,
                "trim_whitespace": False,
            },
        }

    def validate_email(self, value: str) -> str:
        """Validate and normalize the email field."""

        email: str = value.lower()

        if CustomUser.objects.filter(
            email__iexact=email,
        ).exists():
            raise ValidationError(
                "A user with this email already exists."
            )

        return email

    def validate(
        self,
        attrs: dict[str, Any],
    ) -> dict[str, Any]:
        """Validate the password."""

        user: CustomUser = CustomUser(
            email=attrs["email"],
            first_name=attrs["first_name"],
            last_name=attrs["last_name"],
        )

        try:
            validate_password(
                password=attrs["password"],
                user=user,
            )

        except DjangoValidationError as exc:
            raise ValidationError(
                {"password": exc.messages}
            ) from exc

        return super().validate(attrs)

    def create(
        self,
        validated_data: dict[str, Any],
    ) -> CustomUser:
        """Create a user using the custom user manager."""

        try:
            with transaction.atomic():
                return CustomUser.objects.create_user(
                    **validated_data
                )

        except IntegrityError as exc:
            raise ValidationError(
                {
                    "email": [
                        "A user with this email already exists."
                    ]
                }
            ) from exc


class CustomUserUpdateSerializer(CustomUserBaseSerializer):
    """Serializer for updating CustomUser instances."""

    class Meta(CustomUserBaseSerializer.Meta):
        """Meta data of the Serializer."""

        fields = (
            "first_name",
            "last_name",
        )


class UserLoginSerializer(Serializer):
    """Serializer for user login."""

    INVALID_CREDENTIALS = "Invalid email or password."

    email = CharField(
        required=True,
    )

    password = CharField(
        required=True,
        write_only=True,
        trim_whitespace=False,
    )

    def validate_email(self, value: str) -> str:
        """Normalize the email field."""

        return value.lower()

    def validate(
        self,
        attrs: dict[str, Any],
    ) -> dict[str, Any]:
        """Validate user credentials."""

        email: str = attrs["email"]
        password: str = attrs["password"]

        user: CustomUser | None = (
            CustomUser.objects.filter(
                email__iexact=email,
            ).first()
        )

        if (
            not user
            or not user.is_active
            or not user.check_password(password)
        ):
            raise ValidationError(
                detail={
                    "detail": self.INVALID_CREDENTIALS,
                }
            )

        attrs["user"] = user

        return super().validate(attrs)
