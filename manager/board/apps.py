"""
Board app configuration.
"""

from django.apps import AppConfig


class BoardConfig(AppConfig):
    """Configuration for the Board application (Smart Task Engine)."""
    
    default_auto_field = "django.db.models.BigAutoField"
    name = "manager.board"
    verbose_name = "Smart Task Engine (DAG)"
