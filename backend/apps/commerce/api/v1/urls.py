"""Commerce API v1 URL routing."""
from django.urls import path

from .views import CancelSubscriptionView, MyEntitlementsView, MySubscriptionsView, PublicPlanListView

app_name = "commerce-v1"
urlpatterns = [
    path("plans/", PublicPlanListView.as_view(), name="plans"),
    path("me/subscriptions/", MySubscriptionsView.as_view(), name="my-subscriptions"),
    path("me/subscriptions/<uuid:public_id>/cancel/", CancelSubscriptionView.as_view(), name="cancel-subscription"),
    path("me/entitlements/", MyEntitlementsView.as_view(), name="my-entitlements"),
]
