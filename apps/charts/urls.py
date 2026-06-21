from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ChartsViewSet

router = DefaultRouter()
router.register(r'', ChartsViewSet, basename='charts')

urlpatterns = [
    path('', include(router.urls)),
]
