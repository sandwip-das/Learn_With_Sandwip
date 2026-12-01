from django.urls import reverse
from rest_framework.test import APITestCase

from apps.identity.models import Permission, Role, RolePermission, User, UserRoleAssignment
from apps.analytics.models import AnalyticsEvent, AnalyticsDomainArea


class AnalyticsApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="analyst", password="Valid-password-938!")
        self.other = User.objects.create_user(username="learner", password="Valid-password-938!")

    def test_dashboard_requires_global_analytics_grant(self):
        self.client.force_authenticate(self.user)
        self.assertEqual(self.client.get(reverse("analytics-v1:dashboard")).status_code, 403)
        permission = Permission.objects.create(code="analytics.read", module_code="analytics", resource_code="dashboard", action_code="read")
        role = Role.objects.create(name="Analyst", code="analyst")
        RolePermission.objects.create(role=role, permission=permission)
        UserRoleAssignment.objects.create(user=self.user, role=role, assigned_by=self.user, scope_type="global")
        AnalyticsEvent.objects.create(event_name="course.view", domain_area=AnalyticsDomainArea.COURSE, actor_user=self.other)
        response = self.client.get(reverse("analytics-v1:dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["events_last_30_days"], 1)
