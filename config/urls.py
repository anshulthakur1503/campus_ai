"""
Main URL configuration for Smart Campus Management System.
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.http import JsonResponse

# Test view
def test_view(request):
    return JsonResponse({"message": "Server is working!"})

# URL patterns
urlpatterns = [
    path("test/", test_view, name="test"),
    path("admin/", admin.site.urls),
    path("", include("home.urls", namespace="home")),
    path("auth/", include("users.urls", namespace="users-web")),
    path("attendance/", include("attendance.urls", namespace="attendance-web")),
    path("food/", include("food_order.urls", namespace="food-web")),
    path("remedial/", include("remedial.urls", namespace="remedial-web")),
    path("resources/", include("resources.urls", namespace="resources-web")),
    path("api/v1/", include("api.urls")),
]

# Serve static and media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Admin customization
admin.site.site_header = "Smart Campus Management System"
admin.site.site_title = "Campus Admin"
admin.site.index_title = "Dashboard"
