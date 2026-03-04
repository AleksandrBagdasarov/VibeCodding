from django.shortcuts import render

"""Views for Story API."""

from typing import Any

from django.shortcuts import get_object_or_404
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response

from manager.project.models import Project, ProjectMember

from .models import Story
from .serializers import (
    ReconciliationResultSerializer,
    StoryCreateSerializer,
    StoryDetailSerializer,
    StoryListSerializer,
)
from .services import StoryProcessorService


class StoryViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for Story operations.

    This is a custom ViewSet that provides:
    - list: List all stories for a project
    - retrieve: Get details of a story
    - create: Create and process a new story
    - preview: Preview reconciliation without creating story
    """

    permission_classes = [IsAuthenticated]
    serializer_class = StoryDetailSerializer

    def get_queryset(self):
        """Get stories for accessible projects."""
        user = self.request.user
        project_id = self.kwargs.get("project_pk")

        if project_id:
            # Check if user is member of this project
            if not ProjectMember.objects.filter(
                project_id=project_id, user=user
            ).exists():
                return Story.objects.none()
            return Story.objects.filter(project_id=project_id).order_by(
                "-created_at"
            )

        # Get all stories for user's projects
        user_projects = ProjectMember.objects.filter(user=user).values_list(
            "project_id", flat=True
        )
        return Story.objects.filter(project_id__in=user_projects).order_by(
            "-created_at"
        )

    def get_serializer_class(self):
        """Return appropriate serializer."""
        if self.action == "list":
            return StoryListSerializer
        elif self.action == "create":
            return StoryCreateSerializer
        elif self.action == "preview":
            return StoryCreateSerializer
        return StoryDetailSerializer

    def list(self, request: Request, *args, **kwargs) -> Response:
        """List stories for a project."""
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    def retrieve(self, request: Request, *args, **kwargs) -> Response:
        """Get story details."""
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    def create(self, request: Request, *args, **kwargs) -> Response:
        """Create and process a new story.

        POST /api/projects/{project_id}/stories/
        Body:
            {
                "content": "User broke their leg, timeline needs adjustment",
                "auto_apply_changes": true
            }

        Returns:
            - 201: Story created and processed successfully
            - 400: Validation error
            - 403: User not a member of project
            - 404: Project not found
            - 500: Processing error (OpenAI API issue)
        """
        project = self._get_project_or_404()
        self._check_project_membership(project)

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            story = serializer.save()
            detail_serializer = StoryDetailSerializer(story)
            return Response(
                detail_serializer.data, status=status.HTTP_201_CREATED
            )
        except ValueError as e:
            # API key or configuration error
            return Response(
                {
                    "error": str(e),
                    "details": "Check your OpenAI API configuration",
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
        except Exception as e:
            return Response(
                {"error": f"Processing failed: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

    @action(detail=False, methods=["post"], url_path="preview")
    def preview(self, request: Request, *args, **kwargs) -> Response:
        """Preview reconciliation results without creating story.

        POST /api/projects/{project_id}/stories/preview/
        Body:
            {
                "content": "Budget cut in half, need to reduce scope"
            }

        Returns:
            {
                "analysis": "...",
                "impact_level": "HIGH",
                "task_actions": [...],
                "insights": {...}
            }
        """
        project = self._get_project_or_404()
        self._check_project_membership(project)

        # Validate input
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        content = serializer.validated_data["content"]

        try:
            # Run reconciliation without creating story
            processor = StoryProcessorService()
            result = processor.process_story(project, content)

            result_serializer = ReconciliationResultSerializer(data=result)
            result_serializer.is_valid(raise_exception=True)

            return Response(result_serializer.data, status=status.HTTP_200_OK)

        except ValueError as e:
            return Response(
                {
                    "error": str(e),
                    "details": "Check your OpenAI API configuration",
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
        except Exception as e:
            return Response(
                {"error": f"Preview failed: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

    def _get_project_or_404(self) -> Project:
        """Get project from URL."""
        project_id = self.kwargs.get("project_pk")
        return get_object_or_404(Project, id=project_id)

    def _check_project_membership(self, project: Project) -> None:
        """Check if user is member of project."""
        user = self.request.user
        if not ProjectMember.objects.filter(
            project=project, user=user
        ).exists():
            from rest_framework.exceptions import PermissionDenied

            raise PermissionDenied("You are not a member of this project")
