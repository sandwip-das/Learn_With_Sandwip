"""Root URL configuration for Learn With Sandwip."""
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from shared.api.health import HealthCheckView

# Restrict Django Admin strictly to active superusers per architecture spec.
admin.site.site_header = "Learn With Sandwip — Superuser Console"
admin.site.site_title = "LWS Superuser Admin"
admin.site.index_title = "System Administration"
admin.site.has_permission = lambda request: (
    request.user.is_active and request.user.is_superuser
)

urlpatterns = [
    path("health/", HealthCheckView.as_view(), name="health-check"),
    path("superuser-admin/", admin.site.urls),
    path("api/v1/schema/", SpectacularAPIView.as_view(), name="api-schema"),
    path("api/v1/docs/", SpectacularSwaggerView.as_view(url_name="api-schema"), name="api-docs"),
    path("api/v1/identity/", include("apps.identity.api.v1.urls")),
    path("api/v1/learning/", include("apps.learning.api.v1.urls")),
    path("api/v1/academic/", include("apps.academic.api.v1.urls")),
    path("api/v1/commerce/", include("apps.commerce.api.v1.urls")),
    path("api/v1/finance/", include("apps.finance.api.v1.urls")),
    path("api/v1/platform/", include("apps.platform.api.v1.urls")),
    path("api/v1/analytics/", include("apps.analytics.api.v1.urls")),
    path("api/v1/governance/", include("apps.governance.api.v1.urls")),
]
