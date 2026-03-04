"""
User models for Cognitive Project Manager.
Custom user model with email-based authentication.
"""

import uuid
from typing import Any

from django.contrib.auth.models import (
    AbstractBaseUser,
    BaseUserManager,
    PermissionsMixin,
)
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


class UserManager(BaseUserManager["User"]):
    """Custom manager for User model with email as the unique identifier."""

    def create_user(
        self, email: str, password: str | None = None, **extra_fields: Any
    ) -> "User":
        """Create and save a regular user with the given email and password."""
        if not email:
            raise ValueError(_("The Email field must be set"))
        
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(
        self, email: str, password: str | None = None, **extra_fields: Any
    ) -> "User":
        """Create and save a superuser with the given email and password."""
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError(_("Superuser must have is_staff=True."))
        if extra_fields.get("is_superuser") is not True:
            raise ValueError(_("Superuser must have is_superuser=True."))

        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """
    Custom user model that uses email instead of username.
    
    Attributes:
        email: Primary identifier, must be unique
        full_name: User's display name
        is_active: Boolean to soft-delete users
        is_staff: Boolean for admin access
        date_joined: Timestamp of account creation
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text=_("Unique identifier for the user")
    )
    
    email = models.EmailField(
        _("email address"),
        unique=True,
        max_length=255,
        db_index=True,
        help_text=_("Primary email address for authentication")
    )
    
    full_name = models.CharField(
        _("full name"),
        max_length=150,
        blank=True,
        help_text=_("User's display name")
    )
    
    is_active = models.BooleanField(
        _("active"),
        default=True,
        help_text=_(
            "Designates whether this user should be treated as active. "
            "Unselect this instead of deleting accounts."
        ),
    )
    
    is_staff = models.BooleanField(
        _("staff status"),
        default=False,
        help_text=_("Designates whether the user can log into the admin site."),
    )
    
    date_joined = models.DateTimeField(
        _("date joined"),
        default=timezone.now,
        help_text=_("Date and time when the user account was created")
    )
    
    # Metadata fields
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS: list[str] = []  # Email is already required by USERNAME_FIELD

    class Meta:
        verbose_name = _("user")
        verbose_name_plural = _("users")
        db_table = "users"
        ordering = ["-date_joined"]
        indexes = [
            models.Index(fields=["email"]),
            models.Index(fields=["date_joined"]),
        ]

    def __str__(self) -> str:
        """Return string representation of user."""
        return self.email

    def get_full_name(self) -> str:
        """Return the full name for the user."""
        return self.full_name or self.email

    def get_short_name(self) -> str:
        """Return the short name for the user."""
        return self.full_name.split()[0] if self.full_name else self.email.split("@")[0]

    def get_short_name(self) -> str:
        """Return the short name for the user."""
        return self.full_name.split()[0] if self.full_name else self.email.split("@")[0]

