from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from api.views import protected_media_serve


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("api.urls")),
]

# Media serving (dev only - protected_media_serve checks settings.DEBUG)
media_prefix = settings.MEDIA_URL.lstrip("/")
urlpatterns += [
    re_path(rf"^{media_prefix}(?P<path>.*)$", protected_media_serve, name="media_serve"),
]
