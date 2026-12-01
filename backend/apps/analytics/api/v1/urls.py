"""Analytics API v1 URL routing."""
from django.urls import path

from .views import DashboardView, MyExportJobsView

app_name = "analytics-v1"
urlpatterns = [
    path("dashboard/", DashboardView.as_view(), name="dashboard"),
    path("me/exports/", MyExportJobsView.as_view(), name="my-exports"),
]
