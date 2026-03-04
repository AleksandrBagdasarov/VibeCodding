"""
Pytest configuration and shared fixtures.
"""

import pytest
from typing import Any
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

User = get_user_model()


@pytest.fixture
def api_client() -> APIClient:
    """Return a DRF API client."""
    return APIClient()


@pytest.fixture
@pytest.mark.django_db
def user(db: Any) -> User:
    """Create a test user."""
    return User.objects.create_user(
        email="test@example.com",
        password="testpass123",
        full_name="Test User"
    )


@pytest.fixture
@pytest.mark.django_db
def authenticated_client(api_client: APIClient, user: User) -> APIClient:
    """Return an API client authenticated as the test user."""
    api_client.force_authenticate(user=user)
    return api_client


@pytest.fixture
@pytest.mark.django_db
def superuser(db: Any) -> User:
    """Create a test superuser."""
    return User.objects.create_superuser(
        email="admin@example.com",
        password="admin123",
        full_name="Admin User"
    )
