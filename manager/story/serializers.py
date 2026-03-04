"""Serializers for story API endpoints."""

from typing import Any

from rest_framework import serializers

from manager.project.models import Project, Task
from manager.project.serializers import TaskSerializer

from .models import Story
from .services import StoryProcessorService


class StoryListSerializer(serializers.ModelSerializer):
    """Serializer for story list view."""

    author_email = serializers.EmailField(source="author.email", read_only=True)
    total_impact = serializers.SerializerMethodField()

    class Meta:
        """Meta options."""

        model = Story
        fields = [
            "id",
            "content",
            "impact_level",
            "author",
            "author_email",
            "is_processed",
            "tasks_created",
            "tasks_modified",
            "tasks_archived",
            "total_impact",
            "created_at",
            "processed_at",
        ]
        read_only_fields = ["id", "created_at", "processed_at"]

    def get_total_impact(self, obj: Story) -> int:
        """Get total task impact."""
        return obj.get_total_impact()


class StoryDetailSerializer(serializers.ModelSerializer):
    """Serializer for detailed story view."""

    author_email = serializers.EmailField(source="author.email", read_only=True)
    author_full_name = serializers.CharField(
        source="author.full_name", read_only=True
    )
    generated_tasks = TaskSerializer(many=True, read_only=True)

    class Meta:
        """Meta options."""

        model = Story
        fields = [
            "id",
            "content",
            "impact_level",
            "author",
            "author_email",
            "author_full_name",
            "llm_analysis",
            "extracted_insights",
            "is_processed",
            "tasks_created",
            "tasks_modified",
            "tasks_archived",
            "generated_tasks",
            "created_at",
            "updated_at",
            "processed_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at", "processed_at"]


class StoryCreateSerializer(serializers.Serializer):
    """Serializer for creating a story with LLM processing."""

    content = serializers.CharField(
        min_length=10,
        help_text="The narrative update or context change (minimum 10 characters)",
    )
    auto_apply_changes = serializers.BooleanField(
        default=False,
        help_text="Whether to automatically apply recommended task changes",
    )

    def validate_content(self, value: str) -> str:
        """Validate content is meaningful."""
        if not value.strip():
            raise serializers.ValidationError("Content cannot be empty")
        if len(value.strip()) < 10:
            raise serializers.ValidationError(
                "Content is too short (minimum 10 characters)"
            )
        return value.strip()

    def create(self, validated_data: dict[str, Any]) -> Story:
        """Create story and process with LLM.

        This method:
        1. Creates the Story record
        2. Calls StoryProcessorService for reconciliation
        3. Optionally applies recommended changes
        4. Returns the created story

        Raises:
            ValueError: If OpenAI API key not configured or processing fails
        """
        content = validated_data["content"]
        auto_apply = validated_data.get("auto_apply_changes", False)
        project = self.context["project"]
        author = self.context["request"].user

        # Create story
        story = Story.objects.create(
            project=project,
            content=content,
            author=author,
        )

        try:
            # Process with LLM
            processor = StoryProcessorService()
            result = processor.process_story(project, content)

            # Update story with results
            story.mark_processed(
                analysis=result["analysis"],
                insights=result["insights"],
            )
            story.impact_level = result["impact_level"]
            story.save(update_fields=["impact_level"])

            # Apply changes if requested
            if auto_apply:
                self._apply_task_changes(story, result["task_actions"])

            return story

        except Exception as e:
            # Mark story as created but not processed
            story.llm_analysis = f"Error during processing: {str(e)}"
            story.save(update_fields=["llm_analysis"])
            raise

    def _apply_task_changes(self, story: Story, task_actions: list[dict]) -> None:
        """Apply recommended task changes.

        Args:
            story: Story that generated these changes
            task_actions: List of task actions from LLM
        """
        project = story.project
        tasks_created = 0
        tasks_modified = 0
        tasks_archived = 0

        for action_data in task_actions:
            action = action_data["action"]
            task_id = action_data.get("task_id")

            if action == "CREATE":
                # Create new task
                Task.objects.create(
                    project=project,
                    title=action_data["title"],
                    description=action_data["description"],
                    derived_from_story=story,
                    order=project.tasks.count(),
                )
                tasks_created += 1

            elif action == "MODIFY" and task_id:
                # Modify existing task
                try:
                    task = Task.objects.get(id=task_id, project=project)
                    task.title = action_data["title"]
                    task.description = action_data["description"]
                    task.derived_from_story = story
                    task.save()
                    tasks_modified += 1
                except Task.DoesNotExist:
                    pass

            elif action == "ARCHIVE" and task_id:
                # Archive task
                try:
                    task = Task.objects.get(id=task_id, project=project)
                    task.archive(reason=action_data["reason"])
                    tasks_archived += 1
                except Task.DoesNotExist:
                    pass

        # Update story counts
        story.tasks_created = tasks_created
        story.tasks_modified = tasks_modified
        story.tasks_archived = tasks_archived
        story.save(
            update_fields=["tasks_created", "tasks_modified", "tasks_archived"]
        )


class ActionRecommendationSerializer(serializers.Serializer):
    """Serializer for task action recommendations."""

    action = serializers.ChoiceField(
        choices=["CREATE", "MODIFY", "ARCHIVE", "KEEP"]
    )
    task_id = serializers.UUIDField(allow_null=True, required=False)
    title = serializers.CharField()
    description = serializers.CharField()
    reason = serializers.CharField()


class ReconciliationResultSerializer(serializers.Serializer):
    """Serializer for reconciliation preview results."""

    analysis = serializers.CharField()
    impact_level = serializers.ChoiceField(choices=["LOW", "MEDIUM", "HIGH"])
    task_actions = ActionRecommendationSerializer(many=True)
    insights = serializers.JSONField()
