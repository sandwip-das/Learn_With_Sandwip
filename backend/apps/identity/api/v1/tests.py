from django.urls import reverse
from rest_framework.test import APITestCase

from apps.identity.models import AccountStatus, User


class IdentityApiTests(APITestCase):
    def test_registration_and_profile_are_owner_scoped(self):
        response = self.client.post(reverse("identity-v1:register"), {
            "username": "learner-one",
            "email": "one@example.test",
            "password": "Sufficient-Pass-938!",
        }, format="json")
        self.assertEqual(response.status_code, 201)
        user = User.objects.get(username="learner-one")
        self.client.force_authenticate(user)
        response = self.client.get(reverse("identity-v1:me"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["username"], "learner-one")

    def test_suspended_user_cannot_login(self):
        user = User.objects.create_user(username="blocked", email="blocked@example.test", password="Sufficient-Pass-938!")
        user.account_status = AccountStatus.SUSPENDED
        user.save(update_fields=["account_status"])
        response = self.client.post(reverse("identity-v1:login"), {
            "username": "blocked", "password": "Sufficient-Pass-938!",
        }, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertNotIn("access", response.data)

    def test_wrong_password_is_rejected_without_token(self):
        User.objects.create_user(username="valid-user", password="Sufficient-Pass-938!")
        response = self.client.post(reverse("identity-v1:login"), {
            "username": "valid-user", "password": "wrong-password",
        }, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertNotIn("access", response.data)
