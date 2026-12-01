from unittest.mock import patch

from django.test import TestCase, override_settings
from django.utils import timezone

from apps.identity.models import User, UserSession, VerificationPurpose, VerificationToken
from apps.platform.models import Notification, NotificationChannel, NotificationStatus
from config.tasks import deliver_email_notification, purge_expired_identity_records


class BackgroundTaskTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="task-user", email="task@example.test", password="Secure-password-123!")

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_email_delivery_is_idempotent(self):
        notification = Notification.objects.create(
            user=self.user,
            channel=NotificationChannel.EMAIL,
            notification_status=NotificationStatus.PENDING,
            subject="Welcome",
            body="Hello",
        )
        self.assertTrue(deliver_email_notification(notification.pk))
        self.assertFalse(deliver_email_notification(notification.pk))
        notification.refresh_from_db()
        self.assertEqual(notification.notification_status, NotificationStatus.SENT)

    def test_cleanup_removes_expired_verification_and_revokes_sessions(self):
        now = timezone.now()
        VerificationToken.objects.create(
            user=self.user,
            purpose=VerificationPurpose.PASSWORD_RESET,
            token_hash="a" * 64,
            destination=self.user.email,
            expires_at=now,
        )
        session = UserSession.objects.create(
            user=self.user,
            session_key_hash="b" * 64,
            last_seen_at=now,
            expires_at=now,
        )
        result = purge_expired_identity_records()
        self.assertEqual(result["verification_tokens_deleted"], 1)
        session.refresh_from_db()
        self.assertIsNotNone(session.revoked_at)
        self.assertEqual(session.revocation_reason, "expired")
