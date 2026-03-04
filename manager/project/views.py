"""Views for project management.

API views for project CRUD and LLM-driven inception.
"""

from typing import Any

from django.db import models
from django.db.models import QuerySet
from drf_spectacular.utils import OpenApiResponse, extend_schema, extend_schema_view
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response

from .models import Project, ProjectMember, Task
from .serializers import (
    GoalContextSerializer,
    ProjectCreateSerializer,
    ProjectDetailSerializer,
    ProjectInceptSerializer,
    ProjectListSerializer,
    ProjectUpdateSerializer,
    TaskCreateSerializer,
    TaskSerializer,
)
from .services import ProgressService


@extend_schema_view(
    list=extend_schema(
        summary="List user's projects",
        description="Get all projects where the user is owner or member",
        responses={200: ProjectListSerializer(many=True)},
    ),
    retrieve=extend_schema(
        summary="Get project details",
        description="Get detailed project information including tasks and members",
        responses={200: ProjectDetailSerializer},
    ),
    create=extend_schema(
        summary="Create project manually",
        description="Create a new project without LLM (manual entry)",
        request=ProjectCreateSerializer,
        responses={201: ProjectDetailSerializer},
    ),
    update=extend_schema(
        summary="Update project",
        description="Update project details",
        request=ProjectUpdateSerializer,
        responses={200: ProjectDetailSerializer},
    ),
    partial_update=extend_schema(
        summary="Partially update project",
        description="Update specific project fields",
        request=ProjectUpdateSerializer,
        responses={200: ProjectDetailSerializer},
    ),
    destroy=extend_schema(
        summary="Delete project",
        description="Soft delete a project",
        responses={204: None},
    ),
)
class ProjectViewSet(viewsets.ModelViewSet):
    """ViewSet for project management.

    Provides CRUD operations and custom actions for projects.
    """

    permission_classes = [IsAuthenticated]
    lookup_field = "id"

    def get_queryset(self) -> QuerySet[Project]:
        """Get projects for current user.

        Returns projects where user is owner or member.
        Excludes soft-deleted projects.
        """
        user = self.request.user
        return (
            Project.objects.filter(is_deleted=False)
            .filter(
                models.Q(owner=user) | models.Q(members__user=user)
            )
            .select_related("owner")
            .prefetch_related("tasks", "members__user")
            .distinct()
        )

    def get_serializer_class(self) -> type:
        """Return appropriate serializer based on action."""
        if self.action == "list":
            return ProjectListSerializer
        elif self.action in ["retrieve", "incept"]:
            return ProjectDetailSerializer
        elif self.action == "create":
            return ProjectCreateSerializer
        elif self.action in ["update", "partial_update"]:
            return ProjectUpdateSerializer
        return ProjectDetailSerializer

    def perform_create(self, serializer: ProjectCreateSerializer) -> None:
        """Create project with current user as owner."""
        serializer.save(owner=self.request.user)

    def perform_destroy(self, instance: Project) -> None:
        """Soft delete the project."""
        instance.soft_delete()

    @extend_schema(
        summary="Create project with LLM",
        description=(
            "AI-powered project creation. Provide a description of your goal "
            "and the LLM will structure it into a project with tasks."
        ),
        request=ProjectInceptSerializer,
        responses={
            201: ProjectDetailSerializer,
            400: OpenApiResponse(description="Invalid input or LLM error"),
        },
    )
    @action(detail=False, methods=["post"])
    def incept(self, request: Request) -> Response:
        """Create a project using LLM inception.

        This endpoint takes user input and uses OpenAI to generate
        a structured project with tasks.
        """
        serializer = ProjectInceptSerializer(
            data=request.data,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)

        try:
            project = serializer.save()
            detail_serializer = ProjectDetailSerializer(project)
            return Response(
                detail_serializer.data,
                status=status.HTTP_201_CREATED,
            )
        except Exception as e:
            return Response(
                {"error": f"Failed to create project: {str(e)}"},
                status=status.HTTP_400_BAD_REQUEST,
            )

    @extend_schema(
        summary="Get project context",
        description="Get the LLM-generated context for this project",
        responses={
            200: GoalContextSerializer,
            404: OpenApiResponse(description="No context found"),
        },
    )
    @action(detail=True, methods=["get"])
    def context(self, request: Request, id: str = None) -> Response:
        """Get the GoalContext for a project."""
        project = self.get_object()
        try:
            context = project.context
            serializer = GoalContextSerializer(context)
            return Response(serializer.data)
        except Project.context.RelatedObjectDoesNotExist:
            return Response(
                {"error": "No context found for this project"},
                status=status.HTTP_404_NOT_FOUND,
            )

    @extend_schema(
        summary="Get project progress",
        description="Get detailed progress statistics for the project",
        responses={200: dict},
    )
    @action(detail=True, methods=["get"])
    def progress(self, request: Request, id: str = None) -> Response:
        """Get detailed progress statistics."""
        project = self.get_object()
        stats = ProgressService.get_progress_stats(project)
        return Response(stats)


@extend_schema_view(
    list=extend_schema(
        summary="List project tasks",
        description="Get all tasks for a project",
        responses={200: TaskSerializer(many=True)},
    ),
    retrieve=extend_schema(
        summary="Get task details",
        description="Get detailed task information",
        responses={200: TaskSerializer},
    ),
    create=extend_schema(
        summary="Create task",
        description="Add a new task to the project",
        request=TaskCreateSerializer,
        responses={201: TaskSerializer},
    ),
    update=extend_schema(
        summary="Update task",
        description="Update task details",
        request=TaskSerializer,
        responses={200: TaskSerializer},
    ),
    partial_update=extend_schema(
        summary="Partially update task",
        description="Update specific task fields",
        request=TaskSerializer,
        responses={200: TaskSerializer},
    ),
    destroy=extend_schema(
        summary="Delete task",
        description="Delete a task",
        responses={204: None},
    ),
)
class TaskViewSet(viewsets.ModelViewSet):
    """ViewSet for task management."""

    permission_classes = [IsAuthenticated]
    serializer_class = TaskSerializer
    lookup_field = "id"

    def get_queryset(self) -> QuerySet[Task]:
        """Get tasks for projects user has access to."""
        user = self.request.user
        project_id = self.kwargs.get("project_id")

        queryset = Task.objects.select_related("project", "assigned_to")

        # Filter by project if provided in URL
        if project_id:
            queryset = queryset.filter(project_id=project_id)

        # Only show tasks from projects user can access
        queryset = queryset.filter(
            models.Q(project__owner=user) | models.Q(project__members__user=user)
        )

        return queryset.distinct()

    def get_serializer_class(self) -> type:
        """Return appropriate serializer."""
        if self.action == "create":
            return TaskCreateSerializer
        return TaskSerializer

    def perform_create(self, serializer: TaskCreateSerializer) -> None:
        """Create task, associating with project from URL."""
        project_id = self.kwargs.get("project_id")
        if project_id:
            serializer.save(project_id=project_id)
        else:
            serializer.save()

    @extend_schema(
        summary="Toggle task completion",
        description="Mark task as completed or incomplete",
        request=None,
        responses={200: TaskSerializer},
    )
    @action(detail=True, methods=["post"])
    def toggle_complete(self, request: Request, id: str = None, project_id: str = None) -> Response:
        """Toggle task completion status."""
        task = self.get_object()

        if task.is_completed:
            task.mark_incomplete()
        else:
            task.mark_completed()

        serializer = self.get_serializer(task)
        return Response(serializer.data)
