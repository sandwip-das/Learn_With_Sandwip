from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from rest_framework import generics
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.commerce.models import (
    EntitlementStatus,
    Subscription, SubscriptionPlan, SubscriptionStatus, UserEntitlement,
)


class PublicPlanListView(generics.ListAPIView):
    permission_classes = []
    pagination_class = None

    def list(self, request, *args, **kwargs):
        plans = SubscriptionPlan.objects.filter(is_active=True).prefetch_related("prices", "feature_assignments__feature")
        now = timezone.now()
        return Response([{
            "public_id": plan.public_id, "code": plan.code, "name": plan.name,
            "description": plan.description, "billing_interval": plan.billing_interval,
            "interval_count": plan.interval_count,
            "prices": [{"currency_code": price.currency_code, "amount": price.amount}
                       for price in plan.prices.filter(valid_from__lte=now).filter(
                           Q(valid_until__isnull=True) | Q(valid_until__gt=now))],
            "features": [{"code": assignment.feature.code, "name": assignment.feature.name,
                          "value": assignment.feature_value}
                         for assignment in plan.feature_assignments.all()],
        } for plan in plans])


class MySubscriptionsView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):
        subscriptions = Subscription.objects.filter(user=request.user).select_related("plan", "price").order_by("-created_at")
        return Response([{
            "public_id": subscription.public_id,
            "plan": subscription.plan.name,
            "status": subscription.subscription_status,
            "billing_interval": subscription.plan.billing_interval,
            "currency_code": subscription.price.currency_code,
            "amount": subscription.price.amount,
            "current_period_start": subscription.current_period_start,
            "current_period_end": subscription.current_period_end,
            "cancel_at_period_end": subscription.cancel_at_period_end,
        } for subscription in subscriptions])


class CancelSubscriptionView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, public_id):
        with transaction.atomic():
            subscription = Subscription.objects.select_for_update().filter(user=request.user, public_id=public_id).first()
            if subscription is None:
                raise NotFound()
            if subscription.subscription_status != SubscriptionStatus.ACTIVE:
                raise ValidationError("Only active subscriptions can be cancelled.")
            subscription.cancel_at_period_end = True
            subscription.cancelled_at = timezone.now()
            subscription.save(update_fields=["cancel_at_period_end", "cancelled_at", "updated_at"])
        return Response({"public_id": subscription.public_id, "cancel_at_period_end": True})


class MyEntitlementsView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):
        now = timezone.now()
        grants = UserEntitlement.objects.filter(user=request.user, status=EntitlementStatus.ACTIVE,
                    valid_from__lte=now).filter(Q(valid_until__isnull=True) | Q(valid_until__gt=now)).order_by("-valid_from")
        return Response([{
            "public_id": grant.public_id, "scope": grant.entitlement_scope,
            "resource_public_id": grant.resource_public_id, "source": grant.grant_source,
            "valid_from": grant.valid_from, "valid_until": grant.valid_until,
        } for grant in grants])
