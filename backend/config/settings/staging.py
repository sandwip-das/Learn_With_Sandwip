"""Staging settings (PostgreSQL + Redis + Production-like security)."""
import os
from .base import *  # noqa: F401, F403

DEBUG = False

os.environ.setdefault("DATABASE_ENGINE", "postgresql")
DATABASES = get_database_config()  # noqa: F405

MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")  # noqa: F405

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": os.environ.get("REDIS_URL", "redis://redis:6379/0"),
    }
}

SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
REFERRER_POLICY = "strict-origin-when-cross-origin"
