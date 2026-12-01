from django.urls import reverse
from rest_framework.test import APITestCase

from apps.identity.models import User
from apps.platform.models import Notification, NotificationChannel, NotificationStatus


class NotificationApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="notify-one", password="Valid-password-938!")
        self.other = User.objects.create_user(username="notify-two", password="Valid-password-938!")
        self.notification = Notification.objects.create(user=self.user, channel=NotificationChannel.IN_APP, body="Hello")

    def test_notifications_are_private_and_read_state_is_idempotent(self):
        self.client.force_authenticate(self.other)
        response = self.client.get(reverse("platform-v1:my-notifications"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["results"], [])
        self.assertEqual(self.client.post(reverse("platform-v1:notification-read", args=[self.notification.public_id])).status_code, 404)
        self.client.force_authenticate(self.user)
        url = reverse("platform-v1:notification-read", args=[self.notification.public_id])
        self.assertEqual(self.client.post(url).status_code, 200)
        self.notification.refresh_from_db()
        self.assertIsNotNone(self.notification.read_at)
        self.assertEqual(self.notification.notification_status, NotificationStatus.PENDING)
