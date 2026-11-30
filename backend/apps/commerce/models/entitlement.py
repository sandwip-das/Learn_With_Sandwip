"""Entitlement access-grant model decoupling premium access from raw subscription status."""
from django.conf import settings
from django.db import models
from django.db.models import Q

from shared.models import PublicIdModel, TimeStampedModel

from .billing import Subscription, SubscriptionPlan


class EntitlementScope(models.TextChoices):
    ALL_PREMIUM = "all_premium", "All Premium Content"
    DOMAIN = "domain", "Learning Domain"
    SUBJECT = "subject", "Subject"
    COURSE = "course", "Single Course"


class EntitlementSource(models.TextChoices):
    SUBSCRIPTION = "subscription", "Subscription"
    ADMIN_GRANT = "admin_grant", "Administrative Grant"
    PROMOTION = "promotion", "Promotional Access"
    ORGANIZATION = "organization", "Organization License"


class EntitlementStatus(models.TextChoices):
    ACTIVE = "active", "Active"
    EXPIRED = "expired", "Expired"
    REVOKED = "revoked", "Revoked"


class UserEntitlement(PublicIdModel, TimeStampedModel):
    """Fail-closed entitlement grant checked before unlocking premium courses/lessons."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="entitlements",
    )
    subscription = models.ForeignKey(
        Subscription,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="entitlements",
    )
    plan = models.ForeignKey(
        SubscriptionPlan,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="entitlements",
    )
    entitlement_scope = models.CharField(
        max_length=20,
        choices=EntitlementScope.choices,
        default=EntitlementScope.COURSE,
    )
    # UUID public_id of the target Course, Subject, or Domain when scoped
    resource_public_id = models.UUIDField(null=True, blank=True, db_index=True)
    grant_source = models.CharField(
        max_length=20,
        choices=EntitlementSource.choices,
        default=EntitlementSource.ADMIN_GRANT,
    )
    status = models.CharField(
        max_length=20,
        choices=EntitlementStatus.choices,
        default=EntitlementStatus.ACTIVE,
    )
    valid_from = models.DateTimeField()
    valid_until = models.DateTimeField(null=True, blank=True)
    granted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="granted_entitlements",
    )

    class Meta:
        db_table = "user_entitlements"
        constraints = [
            models.CheckConstraint(
                condition=Q(entitlement_scope__in=EntitlementScope.values),
                name="chk_entitlement_scope",
            ),
            models.CheckConstraint(
                condition=Q(grant_source__in=EntitlementSource.values),
                name="chk_entitlement_source",
            ),
            models.CheckConstraint(
                condition=Q(status__in=EntitlementStatus.values),
                name="chk_entitlement_status",
            ),
            models.CheckConstraint(
                condition=Q(valid_until__isnull=True) | Q(valid_until__gt=models.F("valid_from")),
                name="chk_entitlement_validity",
            ),
        ]
        indexes = [
            models.Index(fields=["user", "status", "valid_until"], name="idx_entitlement_user_status"),
        ]
