"""Project models for the Cognitive Project Manager.

This module contains the core models for project management:
- Project: The root entity representing a project/goal
- Task: Individual tasks belonging to a project
- ProjectMember: Many-to-many relationship for project collaborators
- GoalContext: Stores LLM-extracted logic and context
"""

import uuid
from decimal import Decimal
from typing import Any

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone


class ProjectStatus(models.TextChoices):
    """Project status choices."""

    PLANNING = "PLANNING", "Planning"
    ACTIVE = "ACTIVE", "Active"
    ON_HOLD = "ON_HOLD", "On Hold"
    COMPLETED = "COMPLETED", "Completed"
    ARCHIVED = "ARCHIVED", "Archived"


class ProjectMemberRole(models.TextChoices):
    """Project member role choices."""

    VIEWER = "VIEWER", "Viewer"
    EDITOR = "EDITOR", "Editor"
    ADMIN = "ADMIN", "Admin"


class Project(models.Model):
    """Project/Goal model representing an operational journey.

    Follows Single Responsibility Principle: manages project data and basic operations.
    Progress calculation is delegated to a service layer.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255, db_index=True)
    description = models.TextField(blank=True, help_text="Project description or goal")
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="owned_projects",
        help_text="Project owner/creator",
    )
    status = models.CharField(
        max_length=20,
        choices=ProjectStatus.choices,
        default=ProjectStatus.PLANNING,
        db_index=True,
    )
    created_at = models.DateTimeField(default=timezone.now, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    deadline = models.DateTimeField(null=True, blank=True, help_text="Optional deadline")

    # Soft delete support
    is_deleted = models.BooleanField(default=False, db_index=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        """Meta options for Project model."""

        ordering = ["-created_at"]
        verbose_name = "Project"
        verbose_name_plural = "Projects"
        indexes = [
            models.Index(fields=["owner", "-created_at"]),
            models.Index(fields=["status", "-created_at"]),
        ]

    def __str__(self) -> str:
        """Return string representation."""
        return self.title

    def get_progress(self) -> Decimal:
        """Calculate project completion progress.

        Returns:
            Progress percentage (0-100) as Decimal.
            Returns 0 if no tasks exist (handles divide by zero).
        """
        total_tasks = self.tasks.count()
        if total_tasks == 0:
            return Decimal("0.00")

        completed_tasks = self.tasks.filter(is_completed=True).count()
        progress = (Decimal(completed_tasks) / Decimal(total_tasks)) * Decimal("100")
        return progress.quantize(Decimal("0.01"))

    def get_members_count(self) -> int:
        """Get total number of project members including owner."""
        return self.members.count() + 1  # +1 for owner

    def soft_delete(self) -> None:
        """Soft delete the project."""
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save(update_fields=["is_deleted", "deleted_at"])


class Task(models.Model):
    """Task model representing individual work items within a project.

    Follows Single Responsibility: manages task data and completion state.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="tasks",
        help_text="Parent project",
    )
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    is_completed = models.BooleanField(default=False, db_index=True)
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_tasks",
        help_text="User assigned to this task",
    )
    order = models.IntegerField(
        default=0,
        help_text="Task order within project (for sorting)",
    )
    
    # Story link for task provenance
    derived_from_story = models.ForeignKey(
        "story.Story",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="generated_tasks",
        help_text="Story that led to creation/modification of this task",
    )
    
    # Archive support for task refactoring
    is_archived = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Whether task has been archived (replaced by new tasks)",
    )
    archived_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When task was archived",
    )
    archive_reason = models.TextField(
        blank=True,
        help_text="Why this task was archived (usually from story context)",
    )
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        """Meta options for Task model."""

        ordering = ["order", "created_at"]
        verbose_name = "Task"
        verbose_name_plural = "Tasks"
        indexes = [
            models.Index(fields=["project", "is_completed"]),
            models.Index(fields=["assigned_to", "is_completed"]),
        ]

    def __str__(self) -> str:
        """Return string representation."""
        return f"{self.project.title} - {self.title}"

    def mark_completed(self) -> None:
        """Mark task as completed."""
        self.is_completed = True
        self.completed_at = timezone.now()
        self.save(update_fields=["is_completed", "completed_at"])

    def mark_incomplete(self) -> None:
        """Mark task as incomplete."""
        self.is_completed = False
        self.completed_at = None
        self.save(update_fields=["is_completed", "completed_at"])

    def archive(self, reason: str = "") -> None:
        """Archive task (usually due to project pivot/story).

        Args:
            reason: Why the task is being archived
        """
        self.is_archived = True
        self.archived_at = timezone.now()
        self.archive_reason = reason
        self.save(update_fields=["is_archived", "archived_at", "archive_reason"])


class ProjectMember(models.Model):
    """Many-to-many relationship model for project collaborators.

    Follows Open/Closed Principle: roles can be extended without modifying the model.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="members",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="project_memberships",
    )
    role = models.CharField(
        max_length=20,
        choices=ProjectMemberRole.choices,
        default=ProjectMemberRole.VIEWER,
    )
    joined_at = models.DateTimeField(default=timezone.now)

    class Meta:
        """Meta options for ProjectMember model."""

        unique_together = [["project", "user"]]
        verbose_name = "Project Member"
        verbose_name_plural = "Project Members"
        indexes = [
            models.Index(fields=["project", "user"]),
            models.Index(fields=["user", "role"]),
        ]

    def __str__(self) -> str:
        """Return string representation."""
        return f"{self.user.email} - {self.project.title} ({self.role})"

    def can_edit(self) -> bool:
        """Check if member can edit project."""
        return self.role in [ProjectMemberRole.EDITOR, ProjectMemberRole.ADMIN]

    def can_admin(self) -> bool:
        """Check if member has admin rights."""
        return self.role == ProjectMemberRole.ADMIN


class GoalContext(models.Model):
    """Stores LLM-extracted logic and context for a project.

    This model captures the "intelligence" behind project creation,
    storing the conversation and extracted structure.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project = models.OneToOneField(
        Project,
        on_delete=models.CASCADE,
        related_name="context",
        help_text="Associated project",
    )
    user_input = models.TextField(
        help_text="Original user input/conversation that created the project"
    )
    llm_response = models.TextField(
        help_text="Raw LLM response containing extracted logic"
    )
    extracted_data = models.JSONField(
        default=dict,
        help_text="Structured data extracted by LLM (milestones, tasks, etc.)",
    )
    model_version = models.CharField(
        max_length=50,
        default="gpt-4",
        help_text="LLM model version used",
    )
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        """Meta options for GoalContext model."""

        verbose_name = "Goal Context"
        verbose_name_plural = "Goal Contexts"

    def __str__(self) -> str:
        """Return string representation."""
        return f"Context for {self.project.title}"
