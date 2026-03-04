"""
User API views for authentication and user management.
"""

from typing import Any

from django.contrib.auth import get_user_model
from rest_framework import generics, permissions, status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from .serializers import (
    ChangePasswordSerializer,
    UserCreateSerializer,
    UserProfileSerializer,
    UserSerializer,
)

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    """
    API endpoint for user registration.
    
    POST /api/auth/register/
    """
    
    queryset = User.objects.all()
    permission_classes = (permissions.AllowAny,)
    serializer_class = UserCreateSerializer


class UserProfileView(generics.RetrieveUpdateAPIView):
    """
    API endpoint to retrieve and update current user profile.
    
    GET /api/auth/profile/
    PATCH /api/auth/profile/
    """
    
    serializer_class = UserProfileSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_object(self) -> User:
        """Return the current authenticated user."""
        return self.request.user


class ChangePasswordView(APIView):
    """
    API endpoint for changing user password.
    
    POST /api/auth/change-password/
    """
    
    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request: Request) -> Response:
        """Change the user's password."""
        serializer = ChangePasswordSerializer(data=request.data, context={"request": request})
        
        if serializer.is_valid():
            user = request.user
            user.set_password(serializer.validated_data["new_password"])
            user.save()
            
            return Response(
                {"detail": "Password changed successfully."},
                status=status.HTTP_200_OK
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CurrentUserView(generics.RetrieveAPIView):
    """
    API endpoint to get current user details.
    
    GET /api/auth/me/
    """
    
    serializer_class = UserSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_object(self) -> User:
        """Return the current authenticated user."""
        return self.request.user

