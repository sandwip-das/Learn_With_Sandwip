from datetime import timedelta

from django.db.models import Count
from django.utils import timezone
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from apps.identity.models import AssignmentStatus, UserRoleAssignment
from apps.learning.models import Course, PublicationStatus
from apps.academic.models import Enrollment, EnrollmentStatus
from apps.analytics.models import AnalyticsEvent, ExportJob


class HasAnalyticsPermission(IsAuthenticated):
    permission_code = "analytics.read"

    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        return UserRoleAssignment.objects.filter(
            user=request.user,
            assignment_status=AssignmentStatus.ACTIVE,
            role__is_active=True,
            role__role_permissions__permission__code=self.permission_code,
            scope_type="global",
        ).exists()


class DashboardView(generics.GenericAPIView):
    permission_classes = [HasAnalyticsPermission]

    def get(self, request):
        from rest_framework.response import Response
        return Response({
            "published_courses": Course.objects.filter(publication_status=PublicationStatus.PUBLISHED, archived_at__isnull=True).count(),
            "active_enrollments": Enrollment.objects.filter(enrollment_status=EnrollmentStatus.ACTIVE).count(),
            "events_last_30_days": AnalyticsEvent.objects.filter(occurred_at__gte=timezone.now() - timedelta(days=30)).count(),
            "events_by_domain": list(AnalyticsEvent.objects.filter(occurred_at__gte=timezone.now() - timedelta(days=30)).values("domain_area").annotate(count=Count("id")).order_by("domain_area")), 
        })


class MyExportJobsView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):
        from rest_framework.response import Response
        jobs = ExportJob.objects.filter(requested_by=request.user).order_by("-created_at").values(
            "public_id", "export_format", "status", "output_asset_public_id", "expires_at", "created_at"
        )
        return Response(list(jobs))
