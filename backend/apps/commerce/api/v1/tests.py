from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

from apps.commerce.models import BillingInterval, PlanPrice, Subscription, SubscriptionPlan, SubscriptionStatus
from apps.identity.models import User


class CommerceApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="payer-one", password="Valid-password-938!")
        self.other = User.objects.create_user(username="payer-two", password="Valid-password-938!")
        self.plan = SubscriptionPlan.objects.create(code="BASIC", name="Basic", billing_interval=BillingInterval.MONTHLY)
        now = timezone.now()
        self.price = PlanPrice.objects.create(plan=self.plan, currency_code="BDT", amount="10.00", valid_from=now)
        self.subscription = Subscription.objects.create(user=self.user, plan=self.plan, price=self.price,
            subscription_status=SubscriptionStatus.ACTIVE, started_at=now, current_period_start=now,
            current_period_end=now + timezone.timedelta(days=30))

    def test_plan_list_public_and_owned_subscriptions_are_private(self):
        response = self.client.get(reverse("commerce-v1:plans"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[0]["code"], "BASIC")
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get(reverse("commerce-v1:my-subscriptions")).data, [])
        self.assertEqual(self.client.post(reverse("commerce-v1:cancel-subscription", args=[self.subscription.public_id])).status_code, 404)

    def test_owner_can_cancel_at_period_end_not_immediately(self):
        self.client.force_authenticate(self.user)
        response = self.client.post(reverse("commerce-v1:cancel-subscription", args=[self.subscription.public_id]))
        self.assertEqual(response.status_code, 200)
        self.subscription.refresh_from_db()
        self.assertTrue(self.subscription.cancel_at_period_end)
        self.assertEqual(self.subscription.subscription_status, SubscriptionStatus.ACTIVE)
