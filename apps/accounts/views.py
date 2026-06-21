from django.contrib.auth.models import User
from rest_framework import generics, permissions
from rest_framework.response import Response
from .serializers import RegisterSerializer, UserSerializer
from drf_spectacular.utils import extend_schema_view, extend_schema

@extend_schema_view(
    post=extend_schema(
        summary="Yeni Kullanıcı Kaydı", 
        description="Sisteme yeni bir kullanıcının kayıt olmasını sağlar. Frontend: RegisterPage.jsx içinde kullanılır."
    )
)

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = (permissions.AllowAny,)
    serializer_class = RegisterSerializer

@extend_schema_view(
    get=extend_schema(
        summary="Mevcut Kullanıcı Bilgileri", 
        description="JWT token'ı okuyarak anlık giriş yapmış kullanıcının profil bilgilerini döner. Frontend: AppLayout.jsx içinde kullanılır."
    )
)
class UserDetailView(generics.RetrieveAPIView):
    serializer_class = UserSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_object(self):
        return self.request.user
