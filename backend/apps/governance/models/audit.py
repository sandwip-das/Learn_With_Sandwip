"""Append-only audit trail, authorization decisions, and access review models (Database.md Section 16)."""
from django.conf import settings
from django.db import models
from django.db.models import Q

from shared.models import PublicIdModel


class AuditOutcome(models.TextChoices):
    SUCCESS = "success", "Success"
    FAILURE = "failure", "Failure"
    DENIED = "denied", "Denied"


class AuthDecisionType(models.TextChoices):
    ALLOW = "allow", "Allow"
    DENY = "deny", "Deny"
    STEP_UP = "step_up", "Step-Up Auth Required"


class AccessReviewStatus(models.TextChoices):
    OPEN = "open", "Open"
    IN_PROGRESS = "in_progress", "In Progress"
    COMPLETED = "completed", "Completed"
    CANCELLED = "cancelled", "Cancelled"


class AssignmentKind(models.TextChoices):
    ROLE_ASSIGNMENT = "role_assignment", "Role Assignment"
    RESOURCE_ASSIGNMENT = "resource_assignment", "Resource Assignment"


class ReviewDecision(models.TextChoices):
    PENDING = "pending", "Pending"
    CONFIRMED = "confirmed", "Confirmed"
    REVOKE = "revoke", "Revoke"
    ESCALATE = "escalate", "Escalate"


class AuditEvent(PublicIdModel):
    """Append-only audit record for sensitive system actions (never stores passwords/tokens/secrets)."""

    actor_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="acted_audit_events",
    )
    target_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="targeted_audit_events",
    )
    resource_type = models.CharField(max_length=80)
    resource_public_id = models.UUIDField(null=True, blank=True)
    action_code = models.CharField(max_length=100)
    outcome = models.CharField(max_length=20, choices=AuditOutcome.choices)
    reason = models.CharField(max_length=255, null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    request_id = models.UUIDField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = "audit_events"
        constraints = [
            models.CheckConstraint(
                condition=Q(outcome__in=AuditOutcome.values),
                name="chk_audit_events_outcome",
            ),
        ]
        indexes = [
            models.Index(fields=["actor_user", "created_at"], name="idx_audit_actor_created"),
            models.Index(fields=["target_user", "created_at"], name="idx_audit_target_created"),
            models.Index(fields=["action_code", "created_at"], name="idx_audit_action_created"),
        ]


class AuditEventChange(models.Model):
    """Field-level non-secret diff belonging to an AuditEvent."""

    audit_event = models.ForeignKey(
        AuditEvent,
        on_delete=models.PROTECT,
        related_name="changes",
    )
    field_name = models.CharField(max_length=100)
    old_value = models.TextField(null=True, blank=True)
    new_value = models.TextField(null=True, blank=True)

    class Meta:
        db_table = "audit_event_changes"


class AuthorizationDecision(models.Model):
    """Logged RBAC+ABAC policy evaluation outcome."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="authorization_decisions",
    )
    permission_code = models.CharField(max_length=120)
    resource_type = models.CharField(max_length=80)
    resource_public_id = models.UUIDField(null=True, blank=True)
    decision = models.CharField(max_length=10, choices=AuthDecisionType.choices)
    policy_version = models.IntegerField(null=True, blank=True)
    request_id = models.UUIDField(null=True, blank=True)
    decided_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = "authorization_decisions"
        constraints = [
            models.CheckConstraint(
                condition=Q(decision__in=AuthDecisionType.values),
                name="chk_authz_decision_value",
            ),
        ]
        indexes = [
            models.Index(fields=["user", "decided_at"], name="idx_authz_user_decided"),
            models.Index(fields=["permission_code", "decision"], name="idx_authz_perm_decision"),
        ]


class AccessReview(PublicIdModel):
    """Periodic privileged access review campaign (Phase 2)."""

    review_name = models.CharField(max_length=150)
    review_scope = models.CharField(max_length=30)
    started_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="started_access_reviews",
    )
    review_status = models.CharField(
        max_length=20,
        choices=AccessReviewStatus.choices,
        default=AccessReviewStatus.OPEN,
    )
    started_at = models.DateTimeField()
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "access_reviews"
        constraints = [
            models.CheckConstraint(
                condition=Q(review_status__in=AccessReviewStatus.values),
                name="chk_access_reviews_status",
            ),
        ]


class AccessReviewItem(models.Model):
    """Individual role/resource grant evaluated in an AccessReview (Phase 2)."""

    access_review = models.ForeignKey(
        AccessReview,
        on_delete=models.CASCADE,
        related_name="items",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="access_review_items",
    )
    assignment_kind = models.CharField(max_length=25, choices=AssignmentKind.choices)
    assignment_public_id = models.UUIDField()
    review_decision = models.CharField(
        max_length=20,
        choices=ReviewDecision.choices,
        default=ReviewDecision.PENDING,
    )
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="reviewed_access_items",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    review_note = models.CharField(max_length=500, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "access_review_items"
        constraints = [
            models.CheckConstraint(
                condition=Q(assignment_kind__in=AssignmentKind.values),
                name="chk_access_rev_item_kind",
            ),
            models.CheckConstraint(
                condition=Q(review_decision__in=ReviewDecision.values),
                name="chk_access_rev_item_decision",
            ),
        ]
