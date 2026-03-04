"""Comprehensive tests for project management features.

Test coverage includes:
- Models (Project, Task, ProjectMember, GoalContext)
- Services (InceptionService, ProgressService)
- API Views (ProjectViewSet, TaskViewSet)
- Frontend Views (project_list, project_create, project_detail)
"""

from decimal import Decimal
from unittest.mock import MagicMock, patch

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from .models import GoalContext, Project, ProjectMember, ProjectStatus, Task
from .services import InceptionService, MockInceptionService, ProgressService

User = get_user_model()

pytestmark = pytest.mark.django_db


# ==============================================================================
# MODEL TESTS
# ==============================================================================


class TestProjectModel:
    """Test Project model functionality."""

    def test_create_project(self, user):
        """Test creating a basic project."""
        project = Project.objects.create(
            title="Test Project",
            description="A test project",
            owner=user,
            status=ProjectStatus.PLANNING,
        )

        assert project.id is not None
        assert project.title == "Test Project"
        assert project.owner == user
        assert project.status == ProjectStatus.PLANNING
        assert not project.is_deleted

    def test_get_progress_no_tasks(self, project):
        """Test progress calculation with no tasks (handles divide by zero)."""
        progress = project.get_progress()
        assert progress == Decimal("0.00")

    def test_get_progress_with_tasks(self, project):
        """Test progress calculation with tasks."""
        # Create 4 tasks, complete 2
        for i in range(4):
            task = Task.objects.create(
                project=project,
                title=f"Task {i}",
                order=i,
            )
            if i < 2:
                task.mark_completed()

        progress = project.get_progress()
        assert progress == Decimal("50.00")

    def test_get_members_count(self, project, user):
        """Test member count includes owner."""
        # Just owner
        assert project.get_members_count() == 1

        # Add a member
        other_user = User.objects.create_user(email="other@example.com", password="pass")
        ProjectMember.objects.create(project=project, user=other_user)

        assert project.get_members_count() == 2

    def test_soft_delete(self, project):
        """Test soft delete functionality."""
        assert not project.is_deleted
        assert project.deleted_at is None

        project.soft_delete()

        assert project.is_deleted
        assert project.deleted_at is not None


class TestTaskModel:
    """Test Task model functionality."""

    def test_create_task(self, project, user):
        """Test creating a task."""
        task = Task.objects.create(
            project=project,
            title="Test Task",
            description="Task description",
            assigned_to=user,
            order=0,
        )

        assert task.id is not None
        assert task.title == "Test Task"
        assert task.project == project
        assert not task.is_completed
        assert task.assigned_to == user

    def test_mark_completed(self, task):
        """Test marking task as completed."""
        assert not task.is_completed
        assert task.completed_at is None

        task.mark_completed()

        assert task.is_completed
        assert task.completed_at is not None

    def test_mark_incomplete(self, task):
        """Test marking completed task as incomplete."""
        task.mark_completed()
        assert task.is_completed

        task.mark_incomplete()

        assert not task.is_completed
        assert task.completed_at is None


class TestProjectMemberModel:
    """Test ProjectMember model functionality."""

    def test_create_member(self, project):
        """Test creating a project member."""
        user = User.objects.create_user(email="member@example.com", password="pass")
        member = ProjectMember.objects.create(
            project=project,
            user=user,
            role="EDITOR",
        )

        assert member.id is not None
        assert member.project == project
        assert member.user == user
        assert member.role == "EDITOR"

    def test_can_edit(self, project):
        """Test permission checking."""
        user = User.objects.create_user(email="member@example.com", password="pass")

        viewer = ProjectMember.objects.create(project=project, user=user, role="VIEWER")
        assert not viewer.can_edit()
        assert not viewer.can_admin()

        editor = ProjectMember.objects.create(
            project=project,
            user=User.objects.create_user(email="editor@example.com", password="pass"),
            role="EDITOR",
        )
        assert editor.can_edit()
        assert not editor.can_admin()

        admin = ProjectMember.objects.create(
            project=project,
            user=User.objects.create_user(email="admin@example.com", password="pass"),
            role="ADMIN",
        )
        assert admin.can_edit()
        assert admin.can_admin()


# ==============================================================================
# SERVICE TESTS
# ==============================================================================


class TestProgressService:
    """Test ProgressService functionality."""

    def test_calculate_progress(self, project_with_tasks):
        """Test progress calculation."""
        project = project_with_tasks
        progress = ProgressService.calculate_progress(project)

        # 2 out of 5 tasks completed = 40%
        assert progress == Decimal("40.00")

    def test_get_progress_stats(self, project_with_tasks):
        """Test detailed progress statistics."""
        project = project_with_tasks
        stats = ProgressService.get_progress_stats(project)

        assert stats["total_tasks"] == 5
        assert stats["completed_tasks"] == 2
        assert stats["remaining_tasks"] == 3
        assert stats["progress_percentage"] == Decimal("40.00")

    def test_is_project_completed(self, project):
        """Test project completion check."""
        # No tasks
        assert not ProgressService.is_project_completed(project)

        # Create tasks, complete all
        for i in range(3):
            task = Task.objects.create(project=project, title=f"Task {i}", order=i)
            task.mark_completed()

        assert ProgressService.is_project_completed(project)

    def test_get_completion_rate(self, user):
        """Test completion rate across multiple projects."""
        projects = []

        # Project 1: 50% complete
        p1 = Project.objects.create(title="P1", owner=user)
        Task.objects.create(project=p1, title="T1", is_completed=True)
        Task.objects.create(project=p1, title="T2", is_completed=False)
        projects.append(p1)

        # Project 2: 100% complete
        p2 = Project.objects.create(title="P2", owner=user)
        Task.objects.create(project=p2, title="T3", is_completed=True)
        projects.append(p2)

        # Average: (50 + 100) / 2 = 75%
        rate = ProgressService.get_completion_rate(projects)
        assert rate == Decimal("75.00")


class TestMockInceptionService:
    """Test MockInceptionService for testing without API calls."""

    def test_start_project(self):
        """Test mock project creation."""
        service = MockInceptionService()
        project_data, llm_response = service.start_project("Build an ecommerce site")

        assert "title" in project_data
        assert "description" in project_data
        assert "milestones" in project_data
        assert "tasks" in project_data
        assert len(project_data["tasks"]) == 5
        assert len(project_data["milestones"]) == 4

    def test_empty_input_raises_error(self):
        """Test that empty input raises ValueError."""
        service = MockInceptionService()

        with pytest.raises(ValueError, match="User input cannot be empty"):
            service.start_project("")


# ==============================================================================
# API VIEW TESTS
# ==============================================================================


class TestProjectAPI:
    """Test Project API endpoints."""

    def test_list_projects(self, api_client, user, project):
        """Test listing user's projects."""
        url = reverse("project:project-list")
        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]["title"] == project.title

    def test_list_projects_unauthenticated(self):
        """Test listing projects without authentication."""
        client = APIClient()
        url = reverse("project:project-list")
        response = client.get(url)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_create_project_manual(self, api_client, user):
        """Test creating project manually (without LLM)."""
        url = reverse("project:project-list")
        data = {
            "title": "Manual Project",
            "description": "Created manually",
            "status": "PLANNING",
        }

        response = api_client.post(url, data, format="json")

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["title"] == "Manual Project"
        assert response.data["owner"] == user.id

    @patch("manager.project.serializers.InceptionService")
    def test_create_project_with_llm(self, mock_service_class, api_client, user):
        """Test creating project with LLM inception."""
        # Mock the service
        mock_service = MagicMock()
        mock_service.start_project.return_value = (
            {
                "title": "AI Generated Project",
                "description": "Created by AI",
                "milestones": ["M1", "M2"],
                "tasks": [
                    {"title": "Task 1", "description": "Desc 1", "order": 0},
                    {"title": "Task 2", "description": "Desc 2", "order": 1},
                ],
            },
            "Mock LLM response",
        )
        mock_service_class.return_value = mock_service

        url = reverse("project:project-incept")
        data = {
            "user_input": "Build a mobile app for tracking habits",
            "model_version": "gpt-4",
        }

        response = api_client.post(url, data, format="json")

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["title"] == "AI Generated Project"
        assert len(response.data["tasks"]) == 2

    def test_retrieve_project(self, api_client, project):
        """Test retrieving project details."""
        url = reverse("project:project-detail", kwargs={"id": project.id})
        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert response.data["title"] == project.title
        assert "progress" in response.data
        assert "progress_stats" in response.data

    def test_update_project(self, api_client, project):
        """Test updating project."""
        url = reverse("project:project-detail", kwargs={"id": project.id})
        data = {
            "title": "Updated Title",
            "status": "ACTIVE",
        }

        response = api_client.patch(url, data, format="json")

        assert response.status_code == status.HTTP_200_OK
        assert response.data["title"] == "Updated Title"
        assert response.data["status"] == "ACTIVE"

    def test_delete_project(self, api_client, project):
        """Test soft deleting project."""
        url = reverse("project:project-detail", kwargs={"id": project.id})
        response = api_client.delete(url)

        assert response.status_code == status.HTTP_204_NO_CONTENT

        project.refresh_from_db()
        assert project.is_deleted


class TestTaskAPI:
    """Test Task API endpoints."""

    def test_list_tasks(self, api_client, project_with_tasks):
        """Test listing project tasks."""
        url = reverse("project:project-tasks", kwargs={"project_id": project_with_tasks.id})
        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 5

    def test_create_task(self, api_client, project):
        """Test creating a task."""
        url = reverse("project:project-tasks", kwargs={"project_id": project.id})
        data = {
            "title": "New Task",
            "description": "Task description",
            "order": 0,
        }

        response = api_client.post(url, data, format="json")

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["title"] == "New Task"

    def test_toggle_task_completion(self, api_client, task, project):
        """Test toggling task completion."""
        url = reverse(
            "project:project-task-toggle",
            kwargs={"project_id": project.id, "id": task.id},
        )

        # Toggle to completed
        response = api_client.post(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["is_completed"] is True

        # Toggle back to incomplete
        response = api_client.post(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["is_completed"] is False


# ==============================================================================
# FRONTEND VIEW TESTS
# ==============================================================================


class TestFrontendViews:
    """Test frontend HTML views."""

    def test_project_list_view(self, authenticated_client, project):
        """Test project list page."""
        url = reverse("project_list")
        response = authenticated_client.get(url)

        assert response.status_code == 200
        assert b"My Projects" in response.content
        assert project.title.encode() in response.content

    def test_project_create_view(self, authenticated_client):
        """Test project creation page."""
        url = reverse("project_create")
        response = authenticated_client.get(url)

        assert response.status_code == 200
        assert b"Create New Project" in response.content
        assert b"AI Assistant" in response.content

    def test_project_detail_view(self, authenticated_client, project_with_tasks):
        """Test project detail page."""
        url = reverse("project_detail", kwargs={"project_id": project_with_tasks.id})
        response = authenticated_client.get(url)

        assert response.status_code == 200
        assert project_with_tasks.title.encode() in response.content
        assert b"Project Progress" in response.content

    def test_task_toggle_view(self, authenticated_client, task):
        """Test task toggle via form submission."""
        url = reverse("task_toggle", kwargs={"task_id": task.id})
        response = authenticated_client.post(url)

        # Should redirect to project detail
        assert response.status_code == 302

        task.refresh_from_db()
        assert task.is_completed


# ==============================================================================
# INTEGRATION TESTS
# ==============================================================================


class TestProjectCreationFlow:
    """Test complete project creation flow."""

    @patch("manager.project.serializers.InceptionService")
    def test_full_inception_flow(self, mock_service_class, api_client, user):
        """Test end-to-end project creation with LLM."""
        # Setup mock
        mock_service = MagicMock()
        mock_service.start_project.return_value = (
            {
                "title": "E-Commerce Platform",
                "description": "Full-featured online store",
                "milestones": ["Setup", "Development", "Launch"],
                "tasks": [
                    {"title": "Setup Database", "description": "PostgreSQL", "order": 0},
                    {"title": "Create API", "description": "REST API", "order": 1},
                    {"title": "Build Frontend", "description": "React", "order": 2},
                ],
            },
            "Mock response",
        )
        mock_service_class.return_value = mock_service

        # Call inception endpoint
        url = reverse("project:project-incept")
        response = api_client.post(
            url,
            {"user_input": "Build an e-commerce platform with payment integration"},
            format="json",
        )

        # Assertions
        assert response.status_code == status.HTTP_201_CREATED

        # Check project created
        project = Project.objects.get(title="E-Commerce Platform")
        assert project.owner == user

        # Check tasks created
        assert project.tasks.count() == 3

        # Check goal context created
        assert hasattr(project, "context")
        assert project.context.user_input == "Build an e-commerce platform with payment integration"

    def test_progress_updates_with_task_completion(self, api_client, project):
        """Test that progress updates when tasks are completed."""
        # Create tasks
        for i in range(4):
            Task.objects.create(project=project, title=f"Task {i}", order=i)

        # Check initial progress
        stats = ProgressService.get_progress_stats(project)
        assert stats["progress_percentage"] == Decimal("0.00")

        # Complete 2 tasks
        tasks = list(project.tasks.all())
        tasks[0].mark_completed()
        tasks[1].mark_completed()

        # Check updated progress
        stats = ProgressService.get_progress_stats(project)
        assert stats["progress_percentage"] == Decimal("50.00")
