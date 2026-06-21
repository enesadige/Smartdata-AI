from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from apps.core import views as views_core
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.core.urls')),
    path('api/auth/', include('apps.accounts.urls')),
    path('api/datasets/', include('apps.datasets.urls')),
    path('api/analysis/', include('apps.core.analysis_urls')),
    path('api/dashboard/', include([
        path('', views_core.api_dashboard, name='api_dashboard'),
    ])),
    path('api/admin/dashboard-stats/', views_core.api_admin_dashboard_stats, name='api_admin_dashboard_stats'),
    path('api/reports/', views_core.api_reports, name='api_reports'),
    path('api/datasets-list/', views_core.api_datasets_list, name='api_datasets_list'),
    
    # OpenAPI Documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
