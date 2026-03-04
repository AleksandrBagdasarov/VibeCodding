"""Story models for the Cognitive Project Manager.

Stories represent contextual updates and pivots in a project's journey.
They bridge the gap between the static goal and dynamic task generation.
"""

import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone

from manager.project.models import Project


class ImpactLevel(models.TextChoices):
    """Impact level of a story on project tasks."""

    LOW = "LOW", "Low Impact"
    MEDIUM = "MEDIUM", "Medium Impact"
    HIGH = "HIGH", "High Impact"


class Story(models.Model):
    """Story/narrative update for a project.

    Stories capture the evolving context of a project, allowing the system
    to understand changes in direction, constraints, or requirements.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="stories",
        help_text="Project this story belongs to",
    )
    content = models.TextField(
        help_text="The narrative update or context from the user"
    )
    impact_level = models.CharField(
        max_length=10,
        choices=ImpactLevel.choices,
        default=ImpactLevel.MEDIUM,
        help_text="AI-determined impact on project tasks",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="authored_stories",
        help_text="User who created this story",
    )
    
    # LLM Analysis
    llm_analysis = models.TextField(
        blank=True,
        help_text="LLM's analysis of how this story affects the project",
    )
    extracted_insights = models.JSONField(
        default=dict,
        help_text="Structured insights extracted by LLM",
    )
    
    # Task Impact Tracking
    tasks_created = models.IntegerField(
        default=0,
        help_text="Number of new tasks created from this story",
    )
    tasks_modified = models.IntegerField(
        default=0,
        help_text="Number of existing tasks modified by this story",
    )
    tasks_archived = models.IntegerField(
        default=0,
        help_text="Number of tasks archived due to this story",
    )
    
    created_at = models.DateTimeField(default=timezone.now, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Processing status
    is_processed = models.BooleanField(
        default=False,
        help_text="Whether LLM has processed this story",
    )
    processed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When the story was processed by LLM",
    )

    class Meta:
        """Meta options for Story model."""

        ordering = ["-created_at"]
        verbose_name = "Story"
        verbose_name_plural = "Stories"
        indexes = [
            models.Index(fields=["project", "-created_at"]),
            models.Index(fields=["impact_level", "-created_at"]),
        ]

    def __str__(self) -> str:
        """Return string representation."""
        return f"{self.project.title} - {self.content[:50]}..."

    def mark_processed(self, analysis: str, insights: dict) -> None:
        """Mark story as processed with LLM analysis.

        Args:
            analysis: LLM's textual analysis
            insights: Structured insights dictionary
        """
        self.is_processed = True
        self.processed_at = timezone.now()
        self.llm_analysis = analysis
        self.extracted_insights = insights
        self.save(update_fields=[
            "is_processed",
            "processed_at",
            "llm_analysis",
            "extracted_insights",
        ])

    def get_total_impact(self) -> int:
        """Get total number of tasks impacted by this story."""
        return self.tasks_created + self.tasks_modified + self.tasks_archived
