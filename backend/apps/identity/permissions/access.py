from django.db.models import Q
from django.utils import timezone
from rest_framework.permissions import BasePermission

from apps.identity.models import AssignmentStatus, UserRoleAssignment


class ActiveAccountPermission(BasePermission):
    """Allow requests only from active, non-suspended accounts."""

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and getattr(user, "can_authenticate", user.is_active)
        )


class HasPermissionCode(BasePermission):
    """Check effective grants through active global or matching resource roles."""

    permission_code = None
    scope_type = "global"
    scope_public_id = None

    def get_scope(self, request, view, obj=None):
        return self.scope_type, self.scope_public_id

    def has_permission(self, request, view):
        if not ActiveAccountPermission().has_permission(request, view):
            return False
        code = self.permission_code or getattr(view, "required_permission", None) or getattr(getattr(view, "cls", None), "required_permission", None)
        if code is None:
            initkwargs = getattr(view, "initkwargs", {})
            code = initkwargs.get("required_permission")
        if not code:
            return False
        scope_type, scope_id = self.get_scope(request, view)
        scope_type = getattr(view, "scope_type", scope_type)
        scope_id = getattr(view, "scope_public_id", scope_id)
        if scope_type != "global" and not scope_id and not getattr(view, "swagger_fake_view", False):
            return False
        grants = UserRoleAssignment.objects.filter(
            user=request.user,
            assignment_status=AssignmentStatus.ACTIVE,
            role__is_active=True,
            role__role_permissions__permission__code=code,
        ).filter(
            Q(valid_from__isnull=True) | Q(valid_from__lte=timezone.now())
        ).filter(
            Q(valid_until__isnull=True) | Q(valid_until__gt=timezone.now())
        )
        if scope_type == "global":
            return grants.filter(scope_type="global").exists()

        matching = grants.filter(scope_type=scope_type, scope_public_id=scope_id)
        global_grants = grants.filter(scope_type="global")
        return matching.exists() or global_grants.exists()

    def has_object_permission(self, request, view, obj):
        if not self.has_permission(request, view):
            return False
        scope_type, scope_id = self.get_scope(request, view, obj)
        return not scope_id or str(scope_id) == str(getattr(obj, "public_id", ""))
