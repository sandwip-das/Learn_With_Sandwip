"""Scheduled maintenance and notification delivery tasks."""
from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction
from django.utils import timezone


@shared_task(bind=True, autoretry_for=(Exception,), retry_backoff=True, retry_kwargs={"max_retries": 5})
def deliver_email_notification(self, notification_id: int) -> bool:
    """Deliver one queued email notification; retries are safe after successful sends."""
    from apps.platform.models import Notification, NotificationChannel, NotificationStatus

    with transaction.atomic():
        notification = Notification.objects.select_for_update().select_related("user").filter(
            pk=notification_id,
            channel=NotificationChannel.EMAIL,
            notification_status=NotificationStatus.PENDING,
        ).first()
        if notification is None:
            return False
        recipient = notification.user.email
        if not recipient:
            notification.notification_status = NotificationStatus.FAILED
            notification.save(update_fields=["notification_status"])
            return False
        sent = send_mail(
            notification.subject or "Learn With Sandwip notification",
            notification.body,
            settings.DEFAULT_FROM_EMAIL,
            [recipient],
            fail_silently=False,
        )
        if sent:
            notification.notification_status = NotificationStatus.SENT
            notification.sent_at = timezone.now()
        else:
            notification.notification_status = NotificationStatus.FAILED
        notification.save(update_fields=["notification_status", "sent_at"])
        return bool(sent)


@shared_task
def purge_expired_identity_records() -> dict[str, int]:
    """Remove expired one-time tokens and revoke expired tracked sessions."""
    from apps.identity.models import UserSession, VerificationToken

    now = timezone.now()
    expired_tokens, _ = VerificationToken.objects.filter(expires_at__lte=now).delete()
    expired_sessions = UserSession.objects.filter(expires_at__lte=now, revoked_at__isnull=True).update(
        revoked_at=now, revocation_reason="expired"
    )
    return {"verification_tokens_deleted": expired_tokens, "sessions_revoked": expired_sessions}


@shared_task
def purge_expired_export_jobs() -> int:
    """Remove old completed export-job metadata after its expiry has elapsed."""
    from apps.analytics.models import ExportJob, JobStatus

    return ExportJob.objects.filter(
        status=JobStatus.COMPLETED,
        expires_at__isnull=False,
        expires_at__lte=timezone.now(),
    ).delete()[0]


@shared_task
def send_pending_email_notifications(batch_size: int = 100) -> int:
    """Queue pending email notifications for asynchronous delivery."""
    from apps.platform.models import Notification, NotificationChannel, NotificationStatus

    ids = list(Notification.objects.filter(
        channel=NotificationChannel.EMAIL,
        notification_status=NotificationStatus.PENDING,
    ).order_by("created_at").values_list("pk", flat=True)[:max(1, min(batch_size, 500))])
    for notification_id in ids:
        deliver_email_notification.delay(notification_id)
    return len(ids)
