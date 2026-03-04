"""
Integration tests for User authentication API.
"""

import pytest
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APIClient

User = get_user_model()


@pytest.mark.django_db
class TestUserRegistration:
    """Test user registration endpoint."""
    
    def test_register_user_success(self, api_client: APIClient) -> None:
        """Test successful user registration."""
        data = {
            "email": "newuser@example.com",
            "password": "SecurePass123!",
            "password_confirm": "SecurePass123!",
            "full_name": "New User"
        }
        
        response = api_client.post("/api/auth/register/", data)
        
        assert response.status_code == status.HTTP_201_CREATED
        assert User.objects.filter(email="newuser@example.com").exists()
        
    def test_register_user_password_mismatch(self, api_client: APIClient) -> None:
        """Test registration fails with mismatched passwords."""
        data = {
            "email": "newuser@example.com",
            "password": "SecurePass123!",
            "password_confirm": "DifferentPass123!",
            "full_name": "New User"
        }
        
        response = api_client.post("/api/auth/register/", data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert not User.objects.filter(email="newuser@example.com").exists()
        
    def test_register_user_duplicate_email(self, api_client: APIClient, user: User) -> None:
        """Test registration fails with duplicate email."""
        data = {
            "email": user.email,
            "password": "SecurePass123!",
            "password_confirm": "SecurePass123!",
            "full_name": "Another User"
        }
        
        response = api_client.post("/api/auth/register/", data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
class TestUserLogin:
    """Test JWT authentication."""
    
    def test_login_success(self, api_client: APIClient, user: User) -> None:
        """Test successful login returns JWT tokens."""
        data = {
            "email": "test@example.com",
            "password": "testpass123"
        }
        
        response = api_client.post("/api/auth/login/", data)
        
        assert response.status_code == status.HTTP_200_OK
        assert "access" in response.data
        assert "refresh" in response.data
        
    def test_login_invalid_credentials(self, api_client: APIClient) -> None:
        """Test login fails with invalid credentials."""
        data = {
            "email": "nonexistent@example.com",
            "password": "wrongpassword"
        }
        
        response = api_client.post("/api/auth/login/", data)
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestUserProfile:
    """Test user profile endpoints."""
    
    def test_get_current_user(self, authenticated_client: APIClient, user: User) -> None:
        """Test retrieving current user profile."""
        response = authenticated_client.get("/api/auth/me/")
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data["email"] == user.email
        assert response.data["full_name"] == user.full_name
        
    def test_get_current_user_unauthenticated(self, api_client: APIClient) -> None:
        """Test that unauthenticated users cannot access profile."""
        response = api_client.get("/api/auth/me/")
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
