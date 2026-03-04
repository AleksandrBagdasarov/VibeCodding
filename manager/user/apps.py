"""
User app configuration.
"""

from django.apps import AppConfig


class UserConfig(AppConfig):
    """Configuration for the User application."""
    
    default_auto_field = "django.db.models.BigAutoField"
    name = "manager.user"
    verbose_name = "User Management"

