from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProfilingViewSet

router = DefaultRouter()
router.register(r'', ProfilingViewSet, basename='profiling')

urlpatterns = [
    path('', include(router.urls)),
]
