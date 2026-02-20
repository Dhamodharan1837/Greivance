"""
SGRP Main URL Configuration
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('users.urls')),
    path('api/users/', include('users.urls')),
    path('api/tenants/', include('tenants.urls')),
    path('api/grievances/', include('grievances.urls')),
    path('api/clusters/', include('clustering.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
