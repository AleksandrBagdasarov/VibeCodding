"""Serializers for project API endpoints."""

from decimal import Decimal
from typing import Any

from rest_framework import serializers

from manager.user.serializers import UserSerializer

from .models import GoalContext, Project, ProjectMember, Task
from .services import InceptionService, ProgressService


class TaskSerializer(serializers.ModelSerializer):
    """Serializer for Task model."""

    assigned_to_email = serializers.EmailField(
        source="assigned_to.email",
        read_only=True,
        allow_null=True,
    )

    class Meta:
        """Meta options for TaskSerializer."""

        model = Task
        fields = [
            "id",
            "title",
            "description",
            "is_completed",
            "assigned_to",
            "assigned_to_email",
            "order",
            "created_at",
            "updated_at",
            "completed_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at", "completed_at"]


class TaskCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating tasks."""

    class Meta:
        """Meta options for TaskCreateSerializer."""

        model = Task
        fields = ["title", "description", "assigned_to", "order"]


class ProjectMemberSerializer(serializers.ModelSerializer):
    """Serializer for ProjectMember model."""

    user_email = serializers.EmailField(source="user.email", read_only=True)
    user_full_name = serializers.CharField(source="user.full_name", read_only=True)

    class Meta:
        """Meta options for ProjectMemberSerializer."""

        model = ProjectMember
        fields = [
            "id",
            "user",
            "user_email",
            "user_full_name",
            "role",
            "joined_at",
        ]
        read_only_fields = ["id", "joined_at"]


class ProjectListSerializer(serializers.ModelSerializer):
    """Serializer for project list view (lightweight)."""

    owner_email = serializers.EmailField(source="owner.email", read_only=True)
    progress = serializers.SerializerMethodField()
    task_count = serializers.SerializerMethodField()
    member_count = serializers.SerializerMethodField()

    class Meta:
        """Meta options for ProjectListSerializer."""

        model = Project
        fields = [
            "id",
            "title",
            "description",
            "owner",
            "owner_email",
            "status",
            "progress",
            "task_count",
            "member_count",
            "created_at",
            "updated_at",
            "deadline",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_progress(self, obj: Project) -> Decimal:
        """Calculate project progress."""
        return ProgressService.calculate_progress(obj)

    def get_task_count(self, obj: Project) -> int:
        """Get total task count."""
        return obj.tasks.count()

    def get_member_count(self, obj: Project) -> int:
        """Get total member count including owner."""
        return obj.get_members_count()


class ProjectDetailSerializer(serializers.ModelSerializer):
    """Serializer for detailed project view."""

    owner_email = serializers.EmailField(source="owner.email", read_only=True)
    owner_full_name = serializers.CharField(source="owner.full_name", read_only=True)
    progress = serializers.SerializerMethodField()
    progress_stats = serializers.SerializerMethodField()
    tasks = TaskSerializer(many=True, read_only=True)
    members = ProjectMemberSerializer(many=True, read_only=True)

    class Meta:
        """Meta options for ProjectDetailSerializer."""

        model = Project
        fields = [
            "id",
            "title",
            "description",
            "owner",
            "owner_email",
            "owner_full_name",
            "status",
            "progress",
            "progress_stats",
            "tasks",
            "members",
            "created_at",
            "updated_at",
            "deadline",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_progress(self, obj: Project) -> Decimal:
        """Calculate project progress."""
        return ProgressService.calculate_progress(obj)

    def get_progress_stats(self, obj: Project) -> dict[str, Any]:
        """Get detailed progress statistics."""
        return dict(ProgressService.get_progress_stats(obj))


class ProjectCreateSerializer(serializers.ModelSerializer):
    """Serializer for manual project creation (without LLM)."""

    class Meta:
        """Meta options for ProjectCreateSerializer."""

        model = Project
        fields = [
            "title",
            "description",
            "status",
            "deadline",
        ]

    def create(self, validated_data: dict[str, Any]) -> Project:
        """Create project with current user as owner."""
        # Owner is set from request.user in the view
        return super().create(validated_data)


class ProjectInceptSerializer(serializers.Serializer):
    """Serializer for LLM-driven project inception."""

    user_input = serializers.CharField(
        min_length=10,
        help_text="Describe your project or goal (minimum 10 characters)",
    )
    model_version = serializers.CharField(
        default="gpt-4",
        required=False,
        help_text="OpenAI model to use",
    )

    def validate_user_input(self, value: str) -> str:
        """Validate user input is meaningful."""
        if not value.strip():
            raise serializers.ValidationError("User input cannot be empty")
        if len(value.strip()) < 10:
            raise serializers.ValidationError("User input is too short (minimum 10 characters)")
        return value.strip()

    def create(self, validated_data: dict[str, Any]) -> Project:
        """Create project using LLM inception service.

        This method:
        1. Calls InceptionService to get structured project GOAL data
        2. Creates Project and GoalContext (NO tasks yet)
        3. Returns the created project

        Tasks will be created later when the user provides their story/context.

        Raises:
            ValueError: If OpenAI API key is not configured
        """
        user_input = validated_data["user_input"]
        model_version = validated_data.get("model_version", "gpt-4")
        owner = self.context["request"].user

        # Use inception service to get project structure
        # This will raise ValueError if API key is not configured
        service = InceptionService(model=model_version)
        project_data, llm_response = service.start_project(user_input)

        # Create the project (with GOAL only, no tasks)
        project = Project.objects.create(
            title=project_data["title"],
            description=project_data["description"],
            owner=owner,
            status="PLANNING",
        )

        # Create goal context with milestones
        GoalContext.objects.create(
            project=project,
            user_input=user_input,
            llm_response=llm_response,
            extracted_data={
                "milestones": project_data["milestones"],
            },
            model_version=model_version,
        )

        return project


class ProjectUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating project details."""

    class Meta:
        """Meta options for ProjectUpdateSerializer."""

        model = Project
        fields = [
            "title",
            "description",
            "status",
            "deadline",
        ]


class GoalContextSerializer(serializers.ModelSerializer):
    """Serializer for GoalContext model."""

    class Meta:
        """Meta options for GoalContextSerializer."""

        model = GoalContext
        fields = [
            "id",
            "user_input",
            "llm_response",
            "extracted_data",
            "model_version",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]
