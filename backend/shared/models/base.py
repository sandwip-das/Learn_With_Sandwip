"""Technical abstract base models (UUID public_id, UTC timestamps, archival)."""
import uuid
from django.db import models


class TimeStampedModel(models.Model):
    """Abstract base model providing UTC created_at and updated_at timestamps."""

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class PublicIdModel(models.Model):
    """Abstract base model providing an externally safe UUID public_id."""

    public_id = models.UUIDField(
        default=uuid.uuid4,
        editable=False,
        unique=True,
        db_index=True,
    )

    class Meta:
        abstract = True


class ArchivableModel(models.Model):
    """Abstract base model supporting non-destructive archival."""

    archived_at = models.DateTimeField(null=True, blank=True, db_index=True)

    class Meta:
        abstract = True
