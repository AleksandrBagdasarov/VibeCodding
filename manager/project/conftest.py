"""Pytest fixtures for project tests."""

import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from rest_framework.test import APIClient

from manager.project.models import Project, Task

User = get_user_model()


@pytest.fixture
def user(db):
    """Create a test user."""
    return User.objects.create_user(
        email="test@example.com",
        password="testpass123",
        full_name="Test User",
    )


@pytest.fixture
def other_user(db):
    """Create another test user."""
    return User.objects.create_user(
        email="other@example.com",
        password="testpass123",
        full_name="Other User",
    )


@pytest.fixture
def project(user):
    """Create a test project."""
    return Project.objects.create(
        title="Test Project",
        description="A test project for testing",
        owner=user,
        status="PLANNING",
    )


@pytest.fixture
def task(project, user):
    """Create a test task."""
    return Task.objects.create(
        project=project,
        title="Test Task",
        description="A test task",
        assigned_to=user,
        order=0,
    )


@pytest.fixture
def project_with_tasks(user):
    """Create a project with multiple tasks (some completed)."""
    project = Project.objects.create(
        title="Project With Tasks",
        description="Testing progress calculation",
        owner=user,
    )

    # Create 5 tasks, complete 2
    for i in range(5):
        task = Task.objects.create(
            project=project,
            title=f"Task {i + 1}",
            description=f"Description for task {i + 1}",
            order=i,
        )
        if i < 2:
            task.mark_completed()

    return project


@pytest.fixture
def api_client(user):
    """Create an authenticated API client."""
    client = APIClient()
    client.force_authenticate(user=user)
    return client


@pytest.fixture
def authenticated_client(user):
    """Create an authenticated Django test client."""
    client = Client()
    client.force_login(user)
    return client
