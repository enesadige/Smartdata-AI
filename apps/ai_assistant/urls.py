from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AIViewSet

router = DefaultRouter()
router.register(r'', AIViewSet, basename='ai_assistant')

urlpatterns = [
    path('', include(router.urls)),
]
