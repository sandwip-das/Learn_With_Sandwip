"""Analytics event tracking, KPI definitions, reports, and background export jobs."""
from django.conf import settings
from django.db import models
from django.db.models import Q

from shared.models import PublicIdModel, TimeStampedModel


class AnalyticsDomainArea(models.TextChoices):
    USER = "user", "User Analytics"
    COURSE = "course", "Course Analytics"
    ACADEMIC = "academic", "Academic Analytics"
    CONTENT = "content", "Content Analytics"
    COMMERCE = "commerce", "Commerce Analytics"
    FINANCE = "finance", "Finance Analytics"
    PLATFORM = "platform", "Platform Analytics"


class JobStatus(models.TextChoices):
    QUEUED = "queued", "Queued"
    RUNNING = "running", "Running"
    COMPLETED = "completed", "Completed"
    FAILED = "failed", "Failed"


class ExportFormat(models.TextChoices):
    CSV = "csv", "CSV"
    XLSX = "xlsx", "Excel (XLSX)"
    PDF = "pdf", "PDF"
    DOCX = "docx", "Word (DOCX)"
    JSON = "json", "JSON"


class AnalyticsEvent(PublicIdModel):
    """Structured domain event record for operational KPI aggregation."""

    event_name = models.CharField(max_length=100, db_index=True)
    domain_area = models.CharField(max_length=20, choices=AnalyticsDomainArea.choices)
    actor_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="analytics_events",
    )
    session_public_id = models.UUIDField(null=True, blank=True)
    resource_type = models.CharField(max_length=80, null=True, blank=True)
    resource_public_id = models.UUIDField(null=True, blank=True)
    properties = models.JSONField(default=dict, blank=True)
    occurred_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = "analytics_events"
        constraints = [
            models.CheckConstraint(
                condition=Q(domain_area__in=AnalyticsDomainArea.values),
                name="chk_analytics_event_area",
            ),
        ]
        indexes = [
            models.Index(fields=["domain_area", "occurred_at"], name="idx_analytics_area_time"),
            models.Index(fields=["resource_type", "resource_public_id"], name="idx_analytics_resource"),
        ]


class MetricDefinition(TimeStampedModel):
    """Governed KPI / metric specification."""

    code = models.CharField(max_length=80, unique=True)
    name = models.CharField(max_length=150)
    domain_area = models.CharField(max_length=20, choices=AnalyticsDomainArea.choices)
    aggregation_method = models.CharField(max_length=40)
    description = models.TextField(blank=True, default="")
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "analytics_metric_definitions"
        constraints = [
            models.CheckConstraint(
                condition=Q(domain_area__in=AnalyticsDomainArea.values),
                name="chk_analytics_metric_area",
            ),
        ]


class ReportDefinition(PublicIdModel, TimeStampedModel):
    """Authorized report configuration."""

    code = models.CharField(max_length=80, unique=True)
    name = models.CharField(max_length=150)
    domain_area = models.CharField(max_length=20, choices=AnalyticsDomainArea.choices)
    query_specification = models.JSONField(default=dict, blank=True)
    required_permission_code = models.CharField(max_length=120, null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "analytics_report_definitions"
        constraints = [
            models.CheckConstraint(
                condition=Q(domain_area__in=AnalyticsDomainArea.values),
                name="chk_analytics_report_area",
            ),
        ]


class ReportExecution(PublicIdModel):
    """Recorded execution of a ReportDefinition."""

    report = models.ForeignKey(
        ReportDefinition,
        on_delete=models.PROTECT,
        related_name="executions",
    )
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="report_executions",
    )
    parameters = models.JSONField(default=dict, blank=True)
    status = models.CharField(
        max_length=20,
        choices=JobStatus.choices,
        default=JobStatus.QUEUED,
    )
    row_count = models.IntegerField(null=True, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "analytics_report_executions"
        constraints = [
            models.CheckConstraint(
                condition=Q(status__in=JobStatus.values),
                name="chk_analytics_rep_exec_status",
            ),
        ]


class ExportJob(PublicIdModel, TimeStampedModel):
    """Background Celery export job referencing a protected Asset output."""

    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="export_jobs",
    )
    report_execution = models.ForeignKey(
        ReportExecution,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="export_jobs",
    )
    export_format = models.CharField(max_length=10, choices=ExportFormat.choices)
    status = models.CharField(
        max_length=20,
        choices=JobStatus.choices,
        default=JobStatus.QUEUED,
    )
    # References platform.Asset by UUID to keep analytics decoupled
    output_asset_public_id = models.UUIDField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "analytics_export_jobs"
        constraints = [
            models.CheckConstraint(
                condition=Q(export_format__in=ExportFormat.values),
                name="chk_analytics_export_fmt",
            ),
            models.CheckConstraint(
                condition=Q(status__in=JobStatus.values),
                name="chk_analytics_export_status",
            ),
        ]
