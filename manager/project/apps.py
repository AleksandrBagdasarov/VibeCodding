"""
Project app configuration.
"""

from django.apps import AppConfig


class ProjectConfig(AppConfig):
    """Configuration for the Project application."""
    
    default_auto_field = "django.db.models.BigAutoField"
    name = "manager.project"
    verbose_name = "Project Management"
