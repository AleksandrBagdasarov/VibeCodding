"""
Development settings - use SQLite for quick local development.
"""

from .base import *  # noqa: F401, F403

# ==============================================================================
# DEBUG
# ==============================================================================

DEBUG = True

# ==============================================================================
# SECURITY (Relaxed for development)
# ==============================================================================

ALLOWED_HOSTS = ["*"]

SECRET_KEY = "django-insecure-dev-key-change-in-production"

# CORS - Allow all origins in development
CORS_ALLOW_ALL_ORIGINS = True


# ==============================================================================
# DATABASE - Can use SQLite for quick local dev or PostgreSQL
# ==============================================================================

# Option 1: SQLite (fastest for local development without Docker)
# DATABASES = {
#     "default": {
#         "ENGINE": "django.db.backends.sqlite3",
#         "NAME": BASE_DIR / "db.sqlite3",  # noqa: F405
#     }
# }

# Option 2: PostgreSQL (same as production, recommended)
# Uses settings from base.py - ensure Docker container is running
# No changes needed - inherits from base.py


# ==============================================================================
# CACHING - Disable in development
# ==============================================================================

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.dummy.DummyCache",
    }
}


# ==============================================================================
# EMAIL - Console backend for development
# ==============================================================================

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"


# ==============================================================================
# LOGGING - More verbose in development
# ==============================================================================

LOGGING["loggers"]["manager"]["level"] = "DEBUG"  # noqa: F405
LOGGING["loggers"]["django"]["level"] = "DEBUG"  # noqa: F405


# ==============================================================================
# DRF - Add browsable API in development
# ==============================================================================

REST_FRAMEWORK["DEFAULT_RENDERER_CLASSES"] = [  # noqa: F405
    "rest_framework.renderers.JSONRenderer",
    "rest_framework.renderers.BrowsableAPIRenderer",
]


# ==============================================================================
# CHANNELS - Use in-memory layer for development (no Redis required)
# ==============================================================================

CHANNEL_LAYERS = {  # noqa: F405
    "default": {
        "BACKEND": "channels.layers.InMemoryChannelLayer"
    }
}


# ==============================================================================
# DEVELOPER TOOLS
# ==============================================================================

# Enable Django Debug Toolbar if installed
try:
    import debug_toolbar  # noqa: F401
    INSTALLED_APPS += ["debug_toolbar"]  # noqa: F405
    MIDDLEWARE = ["debug_toolbar.middleware.DebugToolbarMiddleware"] + MIDDLEWARE  # noqa: F405
    INTERNAL_IPS = ["127.0.0.1"]
except ImportError:
    pass

# Show emails in console
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

print("[Development] Using development settings")
print(f"[Development] Database: {DATABASES['default']['ENGINE']}")  # noqa: F405
