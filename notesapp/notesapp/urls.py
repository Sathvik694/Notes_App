"""
Root URL configuration for notesapp project.
Routes traffic to the notes app and auth system.
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Django admin panel
    path('admin/', admin.site.urls),

    # Authentication routes (login, signup, logout)
    path('auth/', include('notes.auth_urls')),

    # Main notes application routes
    path('', include('notes.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
