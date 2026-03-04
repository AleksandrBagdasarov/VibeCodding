"""Progress calculation service.

KISS-compliant utility for calculating project completion metrics.
Follows Single Responsibility Principle.
"""

from decimal import Decimal
from typing import TypedDict

from django.db.models import Count, Q

from ..models import Project


class ProgressStats(TypedDict):
    """Type definition for progress statistics."""

    total_tasks: int
    completed_tasks: int
    progress_percentage: Decimal
    remaining_tasks: int


class ProgressService:
    """Service for calculating project progress and statistics.

    This service separates progress calculation logic from models (SRP).
    """

    @staticmethod
    def calculate_progress(project: Project) -> Decimal:
        """Calculate project completion progress.

        Args:
            project: Project instance to calculate progress for

        Returns:
            Progress percentage (0-100) as Decimal with 2 decimal places
        """
        stats = ProgressService.get_progress_stats(project)
        return stats["progress_percentage"]

    @staticmethod
    def get_progress_stats(project: Project) -> ProgressStats:
        """Get detailed progress statistics for a project.

        Args:
            project: Project instance

        Returns:
            ProgressStats dictionary with detailed metrics

        Note:
            Handles divide-by-zero gracefully (returns 0% if no tasks).
        """
        # Use aggregation for efficient calculation
        task_counts = project.tasks.aggregate(
            total=Count("id"),
            completed=Count("id", filter=Q(is_completed=True)),
        )

        total_tasks = task_counts["total"] or 0
        completed_tasks = task_counts["completed"] or 0
        remaining_tasks = total_tasks - completed_tasks

        # Handle divide by zero
        if total_tasks == 0:
            progress = Decimal("0.00")
        else:
            progress = (Decimal(completed_tasks) / Decimal(total_tasks)) * Decimal("100")
            progress = progress.quantize(Decimal("0.01"))

        return ProgressStats(
            total_tasks=total_tasks,
            completed_tasks=completed_tasks,
            progress_percentage=progress,
            remaining_tasks=remaining_tasks,
        )

    @staticmethod
    def is_project_completed(project: Project) -> bool:
        """Check if project is fully completed.

        Args:
            project: Project instance

        Returns:
            True if all tasks are completed, False otherwise
        """
        stats = ProgressService.get_progress_stats(project)
        return stats["progress_percentage"] == Decimal("100.00")

    @staticmethod
    def get_completion_rate(projects: list[Project]) -> Decimal:
        """Calculate overall completion rate across multiple projects.

        Args:
            projects: List of Project instances

        Returns:
            Average completion percentage across all projects
        """
        if not projects:
            return Decimal("0.00")

        total_progress = sum(
            ProgressService.calculate_progress(project) for project in projects
        )
        average = total_progress / Decimal(len(projects))
        return average.quantize(Decimal("0.01"))
