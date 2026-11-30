"""Media asset metadata model (Database.md Section 11)."""
from django.conf import settings
from django.db import models
from django.db.models import Q

from shared.models import PublicIdModel


class AssetVisibility(models.TextChoices):
    PUBLIC = "public", "Public"
    AUTHENTICATED = "authenticated", "Authenticated Users"
    PRIVATE = "private", "Private / Authorized Only"


class AssetScanStatus(models.TextChoices):
    PENDING = "pending", "Pending Scan"
    CLEAN = "clean", "Clean"
    INFECTED = "infected", "Quarantined / Infected"
    FAILED = "failed", "Scan Failed"


class Asset(PublicIdModel):
    """Metadata for images and files stored in public or private object storage."""

    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="uploaded_assets",
    )
    storage_key = models.CharField(max_length=500, unique=True)
    original_filename = models.CharField(max_length=255)
    mime_type = models.CharField(max_length=120)
    file_extension = models.CharField(max_length=12, null=True, blank=True)
    file_size_bytes = models.BigIntegerField()
    width = models.IntegerField(null=True, blank=True)
    height = models.IntegerField(null=True, blank=True)
    sha256_digest = models.CharField(max_length=64)
    visibility = models.CharField(
        max_length=20,
        choices=AssetVisibility.choices,
        default=AssetVisibility.PRIVATE,
    )
    scan_status = models.CharField(
        max_length=20,
        choices=AssetScanStatus.choices,
        default=AssetScanStatus.PENDING,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "assets"
        constraints = [
            models.CheckConstraint(
                condition=Q(file_size_bytes__gte=0),
                name="chk_assets_non_negative_size",
            ),
            models.CheckConstraint(
                condition=Q(visibility__in=AssetVisibility.values),
                name="chk_assets_visibility",
            ),
            models.CheckConstraint(
                condition=Q(scan_status__in=AssetScanStatus.values),
                name="chk_assets_scan_status",
            ),
        ]
        indexes = [
            models.Index(fields=["uploaded_by", "created_at"], name="idx_assets_uploader_created"),
            models.Index(fields=["visibility", "scan_status"], name="idx_assets_vis_scan"),
        ]

    def __str__(self) -> str:
        return f"{self.original_filename} ({self.visibility})"
