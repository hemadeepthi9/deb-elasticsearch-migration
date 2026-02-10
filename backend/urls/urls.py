"""
Main URL Configuration for cnext-backend-deb
"""

from django.contrib import admin
from django.urls import path, include
from django.http import HttpResponse

def service_check(request):
    """Health check endpoint"""
    return HttpResponse("OK", status=200)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", service_check, name="service_check"),
    path("", include("backend.urls.deb_urls")),
    path("", include("backend.urls.user_urls")),
]
