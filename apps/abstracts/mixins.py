from typing import Any

from django.core.cache import cache
from rest_framework.pagination import BasePagination
from rest_framework.request import Request as DRFRequest
from rest_framework.response import Response as DRFResponse
from rest_framework.serializers import Serializer
from rest_framework.status import HTTP_200_OK


class DRFResponseMixin:
    """Mixin to get DRF responses."""

    def get_drf_response(
        self,
        request: DRFRequest,
        data: Any,
        serializer_class: type[Serializer],
        many: bool = False,
        paginator: BasePagination | None = None,
        status_code: int = HTTP_200_OK,
    ) -> DRFResponse:
        """Return serialized data with optional pagination."""

        serializer_context: dict[str, Any] = {
            "request": request,
        }

        if paginator and many:
            objects = paginator.paginate_queryset(
                queryset=data,
                request=request,
                view=self,
            )

            serializer: Serializer = serializer_class(
                objects,
                many=many,
                context=serializer_context,
            )

            return paginator.get_paginated_response(
                serializer.data
            )

        serializer: Serializer = serializer_class(
            data,
            many=many,
            context=serializer_context,
        )

        return DRFResponse(
            data=serializer.data,
            status=status_code,
        )

    def get_valid_serializer(
        self,
        request: DRFRequest,
        serializer_class: type[Serializer],
        instance: Any = None,
    ) -> Serializer:
        """Validate request data using a serializer."""

        serializer: Serializer = serializer_class(
            instance=instance,
            data=request.data,
            context={"request": request},
            partial=request.method == "PATCH",
        )

        serializer.is_valid(raise_exception=True)

        return serializer


class CachedListMixin:
    """Mixin for caching serialized lists."""

    CACHE_TIMEOUT = 60 * 10

    def get_cached_list(
        self,
        request: DRFRequest,
        queryset: Any,
        serializer_class: type[Serializer],
        cache_key: str,
    ) -> DRFResponse:
        """Return cached data or load it from the database."""

        cached_data: list[dict[str, Any]] | None = (
            cache.get(cache_key)
        )

        if cached_data is not None:
            return DRFResponse(
                data=cached_data,
                status=HTTP_200_OK,
            )

        serializer: Serializer = serializer_class(
            queryset,
            many=True,
            context={"request": request},
        )

        data: list[dict[str, Any]] = list(
            serializer.data
        )

        cache.set(
            cache_key,
            data,
            timeout=self.CACHE_TIMEOUT,
        )

        return DRFResponse(
            data=data,
            status=HTTP_200_OK,
        )