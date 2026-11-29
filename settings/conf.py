from datetime import timedelta

from decouple import config

SECRET_KEY = config('BLOG_SECRET_KEY', cast=str)
ENV_ID = config('BLOG_ENV_ID', cast=str)

BLOG_REDIS_URL = config(
    "BLOG_REDIS_URL",
    default="redis://localhost:6379/0",
    cast=str,
)


ACCESS_TOKEN_MINUTES = 15
REFRESH_TOKEN_DAYS = 1

ACCESS_TOKEN_HEADER = "X-Access-Token"
REFRESH_TOKEN_HEADER = "X-Refresh-Token"


REST_FRAMEWORK = {
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.IsAuthenticated",
    ),
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
}


SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(
        minutes=ACCESS_TOKEN_MINUTES,
    ),
    "REFRESH_TOKEN_LIFETIME": timedelta(
        days=REFRESH_TOKEN_DAYS,
    ),
    "ROTATE_REFRESH_TOKENS": False,
    "BLACKLIST_AFTER_ROTATION": False,
    "UPDATE_LAST_LOGIN": False,
    "ALGORITHM": "HS256",
    "SIGNING_KEY": SECRET_KEY,
    "AUTH_HEADER_TYPES": ("Bearer",),
    "AUTH_HEADER_NAME": "HTTP_AUTHORIZATION",
    "USER_ID_FIELD": "id",
    "USER_ID_CLAIM": "user_id",
    "CHECK_USER_IS_ACTIVE": True,
}
