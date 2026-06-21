from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CleaningViewSet

router = DefaultRouter()
router.register(r'', CleaningViewSet, basename='cleaning')

urlpatterns = [
    path('', include(router.urls)),
]
