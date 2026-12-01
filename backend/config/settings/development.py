"""Development settings (defaults to SQLite, supports PostgreSQL via env)."""
import os
from .base import *  # noqa: F401, F403

DEBUG = os.environ.get("DEBUG", "True").lower() == "true"

EMAIL_BACKEND = os.environ.get(
    "EMAIL_BACKEND", "django.core.mail.backends.console.EmailBackend"
)
CELERY_TASK_ALWAYS_EAGER = os.environ.get("CELERY_TASK_ALWAYS_EAGER", "False").lower() == "true"

# Use local memory cache in development when Redis is not running locally
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "lws-dev-cache",
    }
}
