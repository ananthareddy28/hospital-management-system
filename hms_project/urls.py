"""
URL configuration for HMS project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from hospital import views as hospital_views

urlpatterns = [
    # Custom admin URLs (must come BEFORE Django admin to avoid 404)
    # These URLs are also defined in hospital/urls.py with namespace for templates
    path('admin/patients/', hospital_views.admin_patients, name='admin_patients'),
    path('admin/appointments/', hospital_views.admin_appointments, name='admin_appointments'),
    path('admin/invoices/', hospital_views.admin_invoices, name='admin_invoices'),
    # Django admin
    path('admin/', admin.site.urls),
    # Accounts app
    path('accounts/', include('accounts.urls')),
    # API URLs
    path('api/', include('hospital.api_urls')),
    # Hospital app URLs
    path('', include('hospital.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
