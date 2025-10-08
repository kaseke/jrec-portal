"""project URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/2.2/topics/http/urls/
"""

from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.views.static import serve
from django.urls import path, re_path, include  # <-- added re_path here

from users import views
from jrecforms import views as j_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('jrecforms.urls')),
    path('users/', include('users.urls')),

    # Fixed: using re_path for regex URLs
    re_path(r"application-form/users/institutions?", views.get_institutions_by_country),
    re_path(r"detailsofproposedresearch/users/institutions?", views.get_institutions_by_country),

    path('generate_pdf', j_views.generate_pdf, name="generate"),
    path('accounts/', include('allauth.urls')),

    # Serving static files
    re_path(r'^static/(?P<path>.*)$', serve, {'document_root': settings.STATIC_ROOT}),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
