from datetime import timedelta

from django.urls import path
from django.utils import timezone
from rest_framework.test import APITestCase

from apps.identity.models import Permission, Role, RolePermission, User, UserRoleAssignment
from apps.identity.permissions import HasPermissionCode
from rest_framework.views import APIView


class ProtectedView(APIView):
    permission_classes = [HasPermissionCode]
    required_permission = "course.read"

    def get(self, request):
        from rest_framework.response import Response
        return Response({"ok": True})


urlpatterns = [path("test-protected/", ProtectedView.as_view())]


class ScopedPermissionTests(APITestCase):
    """Permission classes are verified directly, independent of root URL routing."""
    def setUp(self):
        from rest_framework.test import APIRequestFactory
        self.factory = APIRequestFactory()
        self.user = User.objects.create_user(username="scoped-user", password="Valid-password-938!")
        self.permission = Permission.objects.create(code="course.read", module_code="learning", resource_code="course", action_code="read")
        self.role = Role.objects.create(name="Course Staff", code="course-staff")
        RolePermission.objects.create(role=self.role, permission=self.permission)

    def grant(self, **kwargs):
        return UserRoleAssignment.objects.create(
            user=self.user, role=self.role, assigned_by=self.user, **kwargs
        )

    def test_active_global_permission_is_accepted(self):
        self.grant(scope_type="global")
        request = self.factory.get("/")
        request.user = self.user
        self.assertTrue(HasPermissionCode().has_permission(request, ProtectedView()))

    def test_expired_grant_does_not_authorize_protected_view(self):
        self.grant(scope_type="global", valid_until=timezone.now() - timedelta(seconds=1))
        request = self.factory.get("/")
        request.user = self.user
        self.assertFalse(HasPermissionCode().has_permission(request, ProtectedView()))

    def test_resource_grant_requires_matching_scope(self):
        from uuid import uuid4
        target = uuid4()
        grant = self.grant(scope_type="course", scope_public_id=target)
        request = self.factory.get("/")
        request.user = self.user
        view = ProtectedView()
        view.required_permission = "course.read"
        permission = HasPermissionCode()
        permission.permission_code = "course.read"
        permission.scope_type = "course"
        permission.scope_public_id = target
        view.initkwargs = {"required_permission": "course.read"}
        view.get_scope = lambda request, view, obj=None: ("course", target)
        view.request = request
        view.args = ()
        view.kwargs = {}
        view.format_kwarg = None
        request.parser_context = {"view": view}
        self.assertTrue(permission.has_permission(request, view))
        view.get_scope = lambda request, view, obj=None: ("course", uuid4())
        permission.scope_public_id = view.get_scope(request, view)[1]
        self.assertFalse(permission.has_permission(request, view))
