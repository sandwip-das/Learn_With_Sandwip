"""Organization, department, and user membership models (Database.md Section 7)."""
from django.conf import settings
from django.db import models
from django.db.models import Q

from shared.models import PublicIdModel, TimeStampedModel


class OrganizationStatus(models.TextChoices):
    ACTIVE = "active", "Active"
    INACTIVE = "inactive", "Inactive"
    ARCHIVED = "archived", "Archived"


class MembershipStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    ACTIVE = "active", "Active"
    SUSPENDED = "suspended", "Suspended"
    ENDED = "ended", "Ended"


class Organization(PublicIdModel, TimeStampedModel):
    """Organizational boundary for future multi-org capability."""

    name = models.CharField(max_length=150)
    code = models.CharField(max_length=50, unique=True)
    status = models.CharField(
        max_length=20,
        choices=OrganizationStatus.choices,
        default=OrganizationStatus.ACTIVE,
    )

    class Meta:
        db_table = "organizations"
        constraints = [
            models.CheckConstraint(
                condition=Q(status__in=OrganizationStatus.values),
                name="chk_organizations_status",
            ),
        ]

    def __str__(self) -> str:
        return self.name


class Department(TimeStampedModel):
    """Hierarchical department within an organization."""

    organization = models.ForeignKey(
        Organization,
        on_delete=models.PROTECT,
        related_name="departments",
    )
    parent_department = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="child_departments",
    )
    name = models.CharField(max_length=120)
    code = models.CharField(max_length=50)
    status = models.CharField(
        max_length=20,
        choices=OrganizationStatus.choices,
        default=OrganizationStatus.ACTIVE,
    )

    class Meta:
        db_table = "departments"
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "code"],
                name="uq_departments_org_code",
            ),
            models.CheckConstraint(
                condition=Q(status__in=OrganizationStatus.values),
                name="chk_departments_status",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.organization.code}:{self.name}"


class UserOrganizationMembership(models.Model):
    """User affiliation to an organization and optional department."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="organization_memberships",
    )
    organization = models.ForeignKey(
        Organization,
        on_delete=models.PROTECT,
        related_name="memberships",
    )
    department = models.ForeignKey(
        Department,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="memberships",
    )
    membership_status = models.CharField(
        max_length=20,
        choices=MembershipStatus.choices,
        default=MembershipStatus.ACTIVE,
    )
    start_at = models.DateTimeField(null=True, blank=True)
    end_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "user_organization_memberships"
        constraints = [
            models.UniqueConstraint(
                fields=["user", "organization", "department"],
                condition=Q(department__isnull=False),
                name="uq_user_org_dept_not_null",
            ),
            models.UniqueConstraint(
                fields=["user", "organization"],
                condition=Q(department__isnull=True),
                name="uq_user_org_dept_null",
            ),
            models.CheckConstraint(
                condition=Q(membership_status__in=MembershipStatus.values),
                name="chk_user_org_membership_status",
            ),
            models.CheckConstraint(
                condition=(
                    Q(end_at__isnull=True)
                    | Q(start_at__isnull=True)
                    | Q(end_at__gt=models.F("start_at"))
                ),
                name="chk_user_org_membership_dates",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.user_id}@{self.organization.code}"
