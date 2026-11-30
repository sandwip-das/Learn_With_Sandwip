"""Subscription, pricing, payment, and idempotent webhook models (Database.md Section 14)."""
from django.conf import settings
from django.db import models
from django.db.models import Q

from shared.models import PublicIdModel, TimeStampedModel


class BillingInterval(models.TextChoices):
    MONTHLY = "monthly", "Monthly"
    QUARTERLY = "quarterly", "Quarterly"
    YEARLY = "yearly", "Yearly"
    LIFETIME = "lifetime", "Lifetime"


class SubscriptionStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    ACTIVE = "active", "Active"
    CANCELLED = "cancelled", "Cancelled"
    EXPIRED = "expired", "Expired"
    FAILED = "failed", "Failed"


class TransactionStatus(models.TextChoices):
    INITIATED = "initiated", "Initiated"
    PENDING = "pending", "Pending"
    SUCCEEDED = "succeeded", "Succeeded"
    FAILED = "failed", "Failed"
    REFUNDED = "refunded", "Refunded"


class WebhookProcessingStatus(models.TextChoices):
    RECEIVED = "received", "Received"
    PROCESSED = "processed", "Processed"
    IGNORED = "ignored", "Ignored"
    FAILED = "failed", "Failed"


class SubscriptionPlan(PublicIdModel, TimeStampedModel):
    """Commercial subscription plan definition."""

    code = models.CharField(max_length=60, unique=True)
    name = models.CharField(max_length=120)
    description = models.TextField(null=True, blank=True)
    billing_interval = models.CharField(max_length=20, choices=BillingInterval.choices)
    interval_count = models.SmallIntegerField(default=1)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "subscription_plans"
        constraints = [
            models.CheckConstraint(
                condition=Q(billing_interval__in=BillingInterval.values),
                name="chk_sub_plans_interval",
            ),
            models.CheckConstraint(
                condition=Q(interval_count__gt=0),
                name="chk_sub_plans_interval_count",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.name} ({self.code})"


class PlanPrice(models.Model):
    """Immutable historical currency-specific pricing record (Database.md 14.2)."""

    plan = models.ForeignKey(
        SubscriptionPlan,
        on_delete=models.PROTECT,
        related_name="prices",
    )
    currency_code = models.CharField(max_length=3)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    valid_from = models.DateTimeField()
    valid_until = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "plan_prices"
        constraints = [
            models.CheckConstraint(
                condition=Q(amount__gte=0),
                name="chk_plan_prices_non_neg",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.plan.code}: {self.currency_code} {self.amount}"


class PlanFeature(models.Model):
    """Capability feature flag linked to plans."""

    code = models.CharField(max_length=80, unique=True)
    name = models.CharField(max_length=120)
    description = models.CharField(max_length=255, null=True, blank=True)

    class Meta:
        db_table = "plan_features"


class PlanFeatureAssignment(models.Model):
    """Junction linking SubscriptionPlan and PlanFeature."""

    plan = models.ForeignKey(
        SubscriptionPlan,
        on_delete=models.CASCADE,
        related_name="feature_assignments",
    )
    feature = models.ForeignKey(
        PlanFeature,
        on_delete=models.PROTECT,
        related_name="plan_assignments",
    )
    feature_value = models.CharField(max_length=120, null=True, blank=True)

    class Meta:
        db_table = "plan_feature_assignments"
        constraints = [
            models.UniqueConstraint(fields=["plan", "feature"], name="uq_plan_feature_assign"),
        ]


class Subscription(PublicIdModel, TimeStampedModel):
    """Customer subscription lifecycle record."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="subscriptions",
    )
    plan = models.ForeignKey(
        SubscriptionPlan,
        on_delete=models.PROTECT,
        related_name="subscriptions",
    )
    price = models.ForeignKey(
        PlanPrice,
        on_delete=models.PROTECT,
        related_name="subscriptions",
    )
    subscription_status = models.CharField(
        max_length=20,
        choices=SubscriptionStatus.choices,
        default=SubscriptionStatus.PENDING,
    )
    started_at = models.DateTimeField()
    current_period_start = models.DateTimeField()
    current_period_end = models.DateTimeField()
    cancel_at_period_end = models.BooleanField(default=False)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    ended_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "subscriptions"
        constraints = [
            models.CheckConstraint(
                condition=Q(subscription_status__in=SubscriptionStatus.values),
                name="chk_subscriptions_status",
            ),
        ]
        indexes = [
            models.Index(
                fields=["user", "subscription_status", "current_period_end"],
                name="idx_sub_user_status_end",
            ),
        ]


class PaymentTransaction(PublicIdModel, TimeStampedModel):
    """Idempotent payment transaction record (never stores card/CVV secrets)."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="payment_transactions",
    )
    subscription = models.ForeignKey(
        Subscription,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="transactions",
    )
    provider_code = models.CharField(max_length=40)
    provider_transaction_id = models.CharField(max_length=150, null=True, blank=True)
    idempotency_key = models.CharField(max_length=100, unique=True)
    currency_code = models.CharField(max_length=3)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    transaction_status = models.CharField(
        max_length=20,
        choices=TransactionStatus.choices,
        default=TransactionStatus.INITIATED,
    )
    paid_at = models.DateTimeField(null=True, blank=True)
    failure_code = models.CharField(max_length=80, null=True, blank=True)

    class Meta:
        db_table = "payment_transactions"
        constraints = [
            models.CheckConstraint(
                condition=Q(amount__gte=0),
                name="chk_pay_tx_non_neg",
            ),
            models.CheckConstraint(
                condition=Q(transaction_status__in=TransactionStatus.values),
                name="chk_pay_tx_status",
            ),
        ]
        indexes = [
            models.Index(fields=["user", "created_at"], name="idx_pay_tx_user_created"),
            models.Index(fields=["provider_code", "provider_transaction_id"], name="idx_pay_tx_provider"),
        ]


class PaymentWebhookEvent(models.Model):
    """Deduplicated provider webhook event record."""

    provider_code = models.CharField(max_length=40)
    provider_event_id = models.CharField(max_length=150)
    event_type = models.CharField(max_length=100)
    received_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    processing_status = models.CharField(
        max_length=20,
        choices=WebhookProcessingStatus.choices,
        default=WebhookProcessingStatus.RECEIVED,
    )
    payload_digest = models.CharField(max_length=64)

    class Meta:
        db_table = "payment_webhook_events"
        constraints = [
            models.UniqueConstraint(
                fields=["provider_code", "provider_event_id"],
                name="uq_pay_webhook_provider_event",
            ),
            models.CheckConstraint(
                condition=Q(processing_status__in=WebhookProcessingStatus.values),
                name="chk_pay_webhook_status",
            ),
        ]
