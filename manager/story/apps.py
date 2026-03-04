"""
Story app configuration.
"""

from django.apps import AppConfig


class StoryConfig(AppConfig):
    """Configuration for the Story application."""
    
    default_auto_field = "django.db.models.BigAutoField"
    name = "manager.story"
    verbose_name = "Story & Narrative Engine"
