"""RBAC models: Role, Permission, RolePermission, UserRoleAssignment, PermissionScopeRule."""
from django.conf import settings
from django.db import models
from django.db.models import Q

from shared.models import PublicIdModel, TimeStampedModel

from .organization import Department, Organization


class RoleType(models.TextChoices):
    SYSTEM = "system", "System Role"
    CUSTOM = "custom", "Custom Role"


class AssignmentStatus(models.TextChoices):
    ACTIVE = "active", "Active"
    EXPIRED = "expired", "Expired"
    REVOKED = "revoked", "Revoked"
    SUSPENDED = "suspended", "Suspended"


class ScopeType(models.TextChoices):
    GLOBAL = "global", "Global"
    ORGANIZATION = "organization", "Organization"
    DEPARTMENT = "department", "Department"
    COURSE = "course", "Course"
    BATCH = "batch", "Batch"
    MODULE = "module", "Module / Section"
    OWN_ACCOUNT = "own_account", "Own Account"
    INDIVIDUAL_RESOURCE = "individual_resource", "Individual Resource"


class Role(PublicIdModel, TimeStampedModel):
    """System or custom RBAC role (Database.md 8.1)."""

    name = models.CharField(max_length=100)
    code = models.CharField(max_length=60, unique=True)
    description = models.TextField(null=True, blank=True)
    role_type = models.CharField(
        max_length=20,
        choices=RoleType.choices,
        default=RoleType.CUSTOM,
    )
    is_system_role = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="created_roles",
    )

    class Meta:
        db_table = "roles"
        constraints = [
            models.CheckConstraint(
                condition=Q(role_type__in=RoleType.values),
                name="chk_roles_role_type",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.name} ({self.code})"


class Permission(models.Model):
    """Stable permission registry entry (Database.md 8.2)."""

    code = models.CharField(max_length=120, unique=True)
    module_code = models.CharField(max_length=60)
    resource_code = models.CharField(max_length=60)
    action_code = models.CharField(max_length=40)
    description = models.CharField(max_length=255, null=True, blank=True)
    is_sensitive = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "permissions"
        indexes = [
            models.Index(fields=["module_code", "resource_code"], name="idx_perm_mod_res"),
        ]

    def __str__(self) -> str:
        return self.code


class RolePermission(models.Model):
    """Many-to-many junction linking Role and Permission (Database.md 8.3)."""

    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        related_name="role_permissions",
    )
    permission = models.ForeignKey(
        Permission,
        on_delete=models.CASCADE,
        related_name="role_permissions",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="granted_role_permissions",
    )

    class Meta:
        db_table = "role_permissions"
        constraints = [
            models.UniqueConstraint(
                fields=["role", "permission"],
                name="uq_role_permissions_role_perm",
            ),
        ]
        indexes = [
            models.Index(fields=["permission"], name="idx_role_perm_permission"),
        ]

    def __str__(self) -> str:
        return f"{self.role.code} -> {self.permission.code}"


class PermissionScopeRule(models.Model):
    """Allowed scope types for each permission (Database.md 8.8)."""

    permission = models.ForeignKey(
        Permission,
        on_delete=models.CASCADE,
        related_name="scope_rules",
    )
    scope_type = models.CharField(max_length=30, choices=ScopeType.choices)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "permission_scope_rules"
        constraints = [
            models.UniqueConstraint(
                fields=["permission", "scope_type"],
                name="uq_permission_scope_rules",
            ),
            models.CheckConstraint(
                condition=Q(scope_type__in=ScopeType.values),
                name="chk_permission_scope_type",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.permission.code}:{self.scope_type}"


class UserRoleAssignment(PublicIdModel):
    """
    Canonical security role assignment with explicit scope and validity window (Database.md 8.4).
    External scopes (course/batch/module) use scope_type + scope_public_id to avoid tight coupling
    of identity to learning/academic.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="role_assignments",
    )
    role = models.ForeignKey(
        Role,
        on_delete=models.PROTECT,
        related_name="user_assignments",
    )
    scope_type = models.CharField(
        max_length=30,
        choices=ScopeType.choices,
        default=ScopeType.GLOBAL,
    )
    organization = models.ForeignKey(
        Organization,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="role_assignments",
    )
    department = models.ForeignKey(
        Department,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="role_assignments",
    )
    # UUID reference for course, batch, or section/module scope
    scope_public_id = models.UUIDField(null=True, blank=True, db_index=True)

    valid_from = models.DateTimeField(null=True, blank=True)
    valid_until = models.DateTimeField(null=True, blank=True)
    assignment_status = models.CharField(
        max_length=20,
        choices=AssignmentStatus.choices,
        default=AssignmentStatus.ACTIVE,
    )
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="assigned_roles",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    revoked_at = models.DateTimeField(null=True, blank=True)
    revoked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="revoked_roles",
    )

    class Meta:
        db_table = "user_role_assignments"
        constraints = [
            models.CheckConstraint(
                condition=Q(scope_type__in=ScopeType.values),
                name="chk_ura_scope_type",
            ),
            models.CheckConstraint(
                condition=Q(assignment_status__in=AssignmentStatus.values),
                name="chk_ura_assignment_status",
            ),
            models.CheckConstraint(
                condition=(
                    Q(valid_until__isnull=True)
                    | Q(valid_from__isnull=True)
                    | Q(valid_until__gt=models.F("valid_from"))
                ),
                name="chk_ura_validity_window",
            ),
            models.UniqueConstraint(
                fields=["user", "role", "scope_type", "organization", "department", "scope_public_id"],
                condition=Q(assignment_status=AssignmentStatus.ACTIVE),
                name="uq_ura_active_grant",
            ),
        ]
        indexes = [
            models.Index(fields=["user", "assignment_status", "valid_until"], name="idx_ura_user_status"),
            models.Index(fields=["role", "assignment_status"], name="idx_ura_role_status"),
            models.Index(fields=["scope_type", "scope_public_id"], name="idx_ura_scope_target"),
        ]

    def __str__(self) -> str:
        return f"{self.user_id}:{self.role.code} ({self.scope_type})"
