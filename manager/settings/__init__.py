"""
Settings selector based on DJANGO_ENVIRONMENT variable.
Defaults to development if not specified.
"""

import os

# Determine which settings to use
ENV = os.environ.get("DJANGO_ENVIRONMENT", "development")

if ENV == "production":
    from .production import *  # noqa: F401, F403
elif ENV == "development":
    from .development import *  # noqa: F401, F403
else:
    raise ValueError(
        f"Invalid DJANGO_ENVIRONMENT: {ENV}. "
        "Must be 'development' or 'production'"
    )

print(f"[Settings] Loaded {ENV} configuration")
