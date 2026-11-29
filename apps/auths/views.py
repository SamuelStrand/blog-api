from typing import Any

from rest_framework.decorators import action
from rest_framework.permissions import (
    AllowAny,
    IsAuthenticated,
)
from rest_framework.request import Request as DRFRequest
from rest_framework.response import Response as DRFResponse
from rest_framework.status import (
    HTTP_200_OK,
    HTTP_201_CREATED,
)
from rest_framework.viewsets import ViewSet
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView

from apps.abstracts.mixins import DRFResponseMixin
from apps.auths.models import CustomUser
from apps.auths.serializers import (
    CustomUserCreateSerializer,
    CustomUserDetailSerializer,
    CustomUserUpdateSerializer,
    UserLoginSerializer,
)
from settings.conf import (
    ACCESS_TOKEN_HEADER,
    REFRESH_TOKEN_HEADER,
)


class UserViewSet(DRFResponseMixin, ViewSet):
    """ViewSet for handling user-related actions."""

    permission_classes = (IsAuthenticated,)

    @action(
        methods=("POST",),
        detail=False,
        url_path="register",
        url_name="register",
        permission_classes=(AllowAny,),
    )
    def register(
        self,
        request: DRFRequest,
        *args: Any,
        **kwargs: Any,
    ) -> DRFResponse:
        """Create a new user instance."""

        serializer = self.get_valid_serializer(
            request=request,
            serializer_class=CustomUserCreateSerializer,
        )

        user: CustomUser = serializer.save()

        return self.get_drf_response(
            request=request,
            data=user,
            serializer_class=CustomUserDetailSerializer,
            status_code=HTTP_201_CREATED,
        )

    @action(
        methods=("POST",),
        detail=False,
        url_path="login",
        url_name="login",
        permission_classes=(AllowAny,),
    )
    def login(
        self,
        request: DRFRequest,
        *args: Any,
        **kwargs: Any,
    ) -> DRFResponse:
        """Handle user login and generate JWT tokens."""

        serializer = self.get_valid_serializer(
            request=request,
            serializer_class=UserLoginSerializer,
        )

        user: CustomUser = serializer.validated_data["user"]

        refresh_token: RefreshToken = (
            RefreshToken.for_user(user)
        )

        access_token: str = str(
            refresh_token.access_token
        )

        response: DRFResponse = self.get_drf_response(
            request=request,
            data=user,
            serializer_class=CustomUserDetailSerializer,
            status_code=HTTP_200_OK,
        )

        response[ACCESS_TOKEN_HEADER] = access_token
        response[REFRESH_TOKEN_HEADER] = str(refresh_token)

        return response

    @action(
        methods=("GET", "PATCH"),
        detail=False,
        url_path="me",
        url_name="me",
        permission_classes=(IsAuthenticated,),
    )
    def me(
        self,
        request: DRFRequest,
        *args: Any,
        **kwargs: Any,
    ) -> DRFResponse:
        """Retrieve or update current user profile."""

        user: CustomUser = request.user

        if request.method == "PATCH":
            serializer = self.get_valid_serializer(
                request=request,
                serializer_class=CustomUserUpdateSerializer,
                instance=user,
            )

            user = serializer.save()

        return self.get_drf_response(
            request=request,
            data=user,
            serializer_class=CustomUserDetailSerializer,
        )


class HeaderTokenRefreshView(TokenRefreshView):
    """Return refreshed JWT token in response headers."""

    permission_classes = (AllowAny,)
    authentication_classes = ()

    def post(
        self,
        request: DRFRequest,
        *args: Any,
        **kwargs: Any,
    ) -> DRFResponse:
        """Refresh access token."""

        response: DRFResponse = super().post(
            request,
            *args,
            **kwargs,
        )

        if response.status_code == HTTP_200_OK:
            access_token: str | None = (
                response.data.pop("access", None)
            )

            response.data.pop("refresh", None)

            if access_token:
                response[ACCESS_TOKEN_HEADER] = (
                    access_token
                )

        return response
