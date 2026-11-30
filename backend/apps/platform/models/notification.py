"""Notification template and delivery models (Database.md Section 18; Phase 2 workflows)."""
from django.conf import settings
from django.db import models
from django.db.models import Q

from apps.identity.models import LanguageCode
from shared.models import PublicIdModel


class NotificationChannel(models.TextChoices):
    IN_APP = "in_app", "In-App"
    EMAIL = "email", "Email"


class NotificationStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    SENT = "sent", "Sent"
    FAILED = "failed", "Failed"
    READ = "read", "Read"


class NotificationTemplate(models.Model):
    """Reusable notification template definition."""

    code = models.CharField(max_length=80, unique=True)
    channel = models.CharField(max_length=20, choices=NotificationChannel.choices)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "notification_templates"
        constraints = [
            models.CheckConstraint(
                condition=Q(channel__in=NotificationChannel.values),
                name="chk_notif_templates_channel",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.code} ({self.channel})"


class NotificationTemplateTranslation(models.Model):
    """Bilingual notification template subject & body."""

    template = models.ForeignKey(
        NotificationTemplate,
        on_delete=models.CASCADE,
        related_name="translations",
    )
    language_code = models.CharField(max_length=5, choices=LanguageCode.choices)
    subject = models.CharField(max_length=180, null=True, blank=True)
    body = models.TextField()

    class Meta:
        db_table = "notification_template_translations"
        constraints = [
            models.UniqueConstraint(
                fields=["template", "language_code"],
                name="uq_notif_tpl_trans_lang",
            ),
            models.CheckConstraint(
                condition=Q(language_code__in=LanguageCode.values),
                name="chk_notif_tpl_trans_lang",
            ),
        ]


class Notification(PublicIdModel):
    """Dispatched or queued user notification record."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    template = models.ForeignKey(
        NotificationTemplate,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="notifications",
    )
    channel = models.CharField(max_length=20, choices=NotificationChannel.choices)
    notification_status = models.CharField(
        max_length=20,
        choices=NotificationStatus.choices,
        default=NotificationStatus.PENDING,
    )
    subject = models.CharField(max_length=180, null=True, blank=True)
    body = models.TextField()
    read_at = models.DateTimeField(null=True, blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "notifications"
        constraints = [
            models.CheckConstraint(
                condition=Q(channel__in=NotificationChannel.values),
                name="chk_notifications_channel",
            ),
            models.CheckConstraint(
                condition=Q(notification_status__in=NotificationStatus.values),
                name="chk_notifications_status",
            ),
        ]
        indexes = [
            models.Index(fields=["user", "read_at", "created_at"], name="idx_notif_user_read_created"),
            models.Index(fields=["notification_status", "created_at"], name="idx_notif_status_created"),
        ]
