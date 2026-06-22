from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView

from dashboard.urls import api_patterns as dashboard_api

urlpatterns = [
    path('', RedirectView.as_view(url='/dashboard/workspace/', permanent=False)),
    path('admin/', admin.site.urls),
    path('api/', include('crm.urls')),
    path('api/dashboard/', include(dashboard_api)),
    path('api/integration/', include('integration.urls')),
    path('dashboard/', include('dashboard.urls')),

    # API 自动文档（drf-spectacular）
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
