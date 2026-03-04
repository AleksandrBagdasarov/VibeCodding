"""Admin configuration for project models."""

from django.contrib import admin
from django.utils.html import format_html

from .models import GoalContext, Project, ProjectMember, Task


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    """Admin interface for Project model."""

    list_display = ["title", "owner", "status", "progress_display", "created_at"]
    list_filter = ["status", "created_at", "is_deleted"]
    search_fields = ["title", "description", "owner__email"]
    readonly_fields = ["id", "created_at", "updated_at", "progress_display"]
    date_hierarchy = "created_at"
    
    fieldsets = [
        (
            "Basic Information",
            {
                "fields": ["id", "title", "description", "owner", "status"],
            },
        ),
        (
            "Dates",
            {
                "fields": ["created_at", "updated_at", "deadline"],
            },
        ),
        (
            "Soft Delete",
            {
                "fields": ["is_deleted", "deleted_at"],
                "classes": ["collapse"],
            },
        ),
    ]

    def progress_display(self, obj: Project) -> str:
        """Display progress with visual indicator."""
        progress = obj.get_progress()
        color = "green" if progress == 100 else "orange" if progress >= 50 else "red"
        return format_html(
            '<span style="color: {};">{:.1f}%</span>',
            color,
            progress,
        )

    progress_display.short_description = "Progress"


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    """Admin interface for Task model."""

    list_display = ["title", "project", "assigned_to", "is_completed", "created_at"]
    list_filter = ["is_completed", "created_at", "project"]
    search_fields = ["title", "description", "project__title"]
    readonly_fields = ["id", "created_at", "updated_at", "completed_at"]
    autocomplete_fields = ["project", "assigned_to"]
    
    fieldsets = [
        (
            "Task Information",
            {
                "fields": ["id", "project", "title", "description", "order"],
            },
        ),
        (
            "Assignment",
            {
                "fields": ["assigned_to", "is_completed"],
            },
        ),
        (
            "Dates",
            {
                "fields": ["created_at", "updated_at", "completed_at"],
            },
        ),
    ]


@admin.register(ProjectMember)
class ProjectMemberAdmin(admin.ModelAdmin):
    """Admin interface for ProjectMember model."""

    list_display = ["user", "project", "role", "joined_at"]
    list_filter = ["role", "joined_at"]
    search_fields = ["user__email", "project__title"]
    readonly_fields = ["id", "joined_at"]
    autocomplete_fields = ["project", "user"]


@admin.register(GoalContext)
class GoalContextAdmin(admin.ModelAdmin):
    """Admin interface for GoalContext model."""

    list_display = ["project", "model_version", "created_at"]
    list_filter = ["model_version", "created_at"]
    search_fields = ["project__title", "user_input"]
    readonly_fields = ["id", "created_at"]
    autocomplete_fields = ["project"]
    
    fieldsets = [
        (
            "Project Information",
            {
                "fields": ["id", "project", "model_version"],
            },
        ),
        (
            "Conversation",
            {
                "fields": ["user_input", "llm_response"],
            },
        ),
        (
            "Extracted Data",
            {
                "fields": ["extracted_data"],
            },
        ),
        (
            "Metadata",
            {
                "fields": ["created_at"],
            },
        ),
    ]
