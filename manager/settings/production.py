"""
Production settings - security hardened, performance optimized.
All sensitive data must come from environment variables.
"""

import os

from .base import *  # noqa: F401, F403

# ==============================================================================
# SECURITY
# ==============================================================================

DEBUG = False

# Secret key MUST be set via environment variable
SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]  # Crash if not set

# Strict host validation
ALLOWED_HOSTS = os.environ.get("ALLOWED_HOSTS", "").split(",")
if not ALLOWED_HOSTS or ALLOWED_HOSTS == [""]:
    raise ValueError("ALLOWED_HOSTS must be set in production")

# HTTPS/Security settings
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000  # 1 year
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_BROWSER_XSS_FILTER = True
X_FRAME_OPTIONS = "DENY"


# ==============================================================================
# DATABASE
# ==============================================================================

# Force atomic requests for data integrity
DATABASES["default"]["ATOMIC_REQUESTS"] = True  # noqa: F405
DATABASES["default"]["CONN_MAX_AGE"] = 600  # noqa: F405


# ==============================================================================
# CACHING (Redis)
# ==============================================================================

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": os.environ.get("REDIS_URL", "redis://localhost:6379/1"),
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        },
        "KEY_PREFIX": "cognitive_pm",
        "TIMEOUT": 300,
    }
}


# ==============================================================================
# EMAIL
# ==============================================================================

# Configure for actual email service (e.g., SendGrid, AWS SES)
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = os.environ.get("EMAIL_HOST", "smtp.gmail.com")
EMAIL_PORT = int(os.environ.get("EMAIL_PORT", "587"))
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "")
DEFAULT_FROM_EMAIL = os.environ.get("DEFAULT_FROM_EMAIL", "noreply@cognitivepm.com")


# ==============================================================================
# LOGGING
# ==============================================================================

# Production logging - send errors to external service
LOGGING["handlers"]["console"]["level"] = "WARNING"  # noqa: F405
LOGGING["loggers"]["django"]["level"] = "WARNING"  # noqa: F405
LOGGING["loggers"]["manager"]["level"] = "INFO"  # noqa: F405

# TODO: Add Sentry or similar error tracking
# import sentry_sdk
# from sentry_sdk.integrations.django import DjangoIntegration
# 
# sentry_sdk.init(
#     dsn=os.environ.get("SENTRY_DSN"),
#     integrations=[DjangoIntegration()],
#     traces_sample_rate=0.1,
#     send_default_pii=False,
# )


# ==============================================================================
# STATIC FILES
# ==============================================================================

# Ensure collectstatic has been run
STATIC_ROOT = BASE_DIR / "staticfiles"  # noqa: F405
STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"


# ==============================================================================
# REST FRAMEWORK - Production optimizations
# ==============================================================================

# Remove browsable API
REST_FRAMEWORK["DEFAULT_RENDERER_CLASSES"] = [  # noqa: F405
    "rest_framework.renderers.JSONRenderer",
]

# Add throttling
REST_FRAMEWORK["DEFAULT_THROTTLE_CLASSES"] = [  # noqa: F405
    "rest_framework.throttling.AnonRateThrottle",
    "rest_framework.throttling.UserRateThrottle",
]
REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"] = {  # noqa: F405
    "anon": "100/hour",
    "user": "1000/hour",
}


# ==============================================================================
# CORS - Strict origins only
# ==============================================================================

CORS_ALLOW_ALL_ORIGINS = False  # Strict in production
# CORS_ALLOWED_ORIGINS must be set in base.py via env var


# ==============================================================================
# CHANNELS - Redis channel layer required
# ==============================================================================

# Uses Redis configuration from base.py
# Ensure Redis is available in production


print("[Production] Using production settings")
print("[Production] Security features enabled")
print("[Production] Security features enabled")
