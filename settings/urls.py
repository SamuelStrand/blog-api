from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auths/", include("apps.auths.urls")),
    path("api/blog/", include("apps.blog.urls")),
]