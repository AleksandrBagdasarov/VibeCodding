from django.contrib import admin

"""Admin interface for Story models."""

from django.contrib import admin
from django.utils.html import format_html

from .models import Story


@admin.register(Story)
class StoryAdmin(admin.ModelAdmin):
    """Admin interface for Story model."""

    list_display = [
        "id",
        "project_link",
        "content_preview",
        "impact_level_badge",
        "author",
        "is_processed",
        "total_impact_display",
        "created_at",
    ]
    list_filter = [
        "impact_level",
        "is_processed",
        "created_at",
    ]
    search_fields = [
        "content",
        "project__name",
        "author__email",
    ]
    readonly_fields = [
        "id",
        "llm_analysis",
        "extracted_insights",
        "tasks_created",
        "tasks_modified",
        "tasks_archived",
        "is_processed",
        "processed_at",
        "created_at",
        "updated_at",
    ]
    fieldsets = [
        (
            "Story Information",
            {
                "fields": [
                    "id",
                    "project",
                    "author",
                    "content",
                    "created_at",
                    "updated_at",
                ]
            },
        ),
        (
            "LLM Processing",
            {
                "fields": [
                    "is_processed",
                    "processed_at",
                    "impact_level",
                    "llm_analysis",
                    "extracted_insights",
                ]
            },
        ),
        (
            "Task Impact",
            {
                "fields": [
                    "tasks_created",
                    "tasks_modified",
                    "tasks_archived",
                ]
            },
        ),
    ]
    ordering = ["-created_at"]
    date_hierarchy = "created_at"

    def project_link(self, obj: Story) -> str:
        """Return a link to the project."""
        return format_html(
            '<a href="/admin/project/project/{}/change/">{}</a>',
            obj.project.id,
            obj.project.name,
        )

    project_link.short_description = "Project"

    def content_preview(self, obj: Story) -> str:
        """Return a preview of the content."""
        max_length = 60
        if len(obj.content) > max_length:
            return f"{obj.content[:max_length]}..."
        return obj.content

    content_preview.short_description = "Content"

    def impact_level_badge(self, obj: Story) -> str:
        """Return a colored badge for impact level."""
        colors = {
            "LOW": "#28a745",  # Green
            "MEDIUM": "#ffc107",  # Yellow
            "HIGH": "#dc3545",  # Red
        }
        color = colors.get(obj.impact_level, "#6c757d")
        return format_html(
            '<span style="background-color: {}; color: white; '
            'padding: 3px 10px; border-radius: 3px; font-weight: bold;">'
            "{}</span>",
            color,
            obj.impact_level,
        )

    impact_level_badge.short_description = "Impact"

    def total_impact_display(self, obj: Story) -> str:
        """Return total task impact count."""
        total = obj.get_total_impact()
        if total == 0:
            return "-"
        return format_html(
            '<span style="font-weight: bold; color: #007bff;">{}</span>',
            total,
        )

    total_impact_display.short_description = "Total Tasks Affected"
