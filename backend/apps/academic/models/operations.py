"""Academic operations: Batch, ResourceAssignment, Enrollment, LessonProgress (Database.md Sections 9 & 12)."""
from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils import timezone

from apps.identity.models import Role
from apps.learning.models import Course, CourseSection, Lesson
from shared.models import PublicIdModel, TimeStampedModel


class BatchStatus(models.TextChoices):
    PLANNED = "planned", "Planned"
    ACTIVE = "active", "Active"
    COMPLETED = "completed", "Completed"
    CANCELLED = "cancelled", "Cancelled"
    ARCHIVED = "archived", "Archived"


class ResourceAssignmentStatus(models.TextChoices):
    ACTIVE = "active", "Active"
    EXPIRED = "expired", "Expired"
    REVOKED = "revoked", "Revoked"


class EnrollmentStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    ACTIVE = "active", "Active"
    COMPLETED = "completed", "Completed"
    CANCELLED = "cancelled", "Cancelled"
    EXPIRED = "expired", "Expired"
    SUSPENDED = "suspended", "Suspended"


class ProgressStatus(models.TextChoices):
    NOT_STARTED = "not_started", "Not Started"
    IN_PROGRESS = "in_progress", "In Progress"
    COMPLETED = "completed", "Completed"


class Batch(PublicIdModel, TimeStampedModel):
    """Course cohort / batch lifecycle (Database.md 9.3)."""

    course = models.ForeignKey(
        Course,
        on_delete=models.PROTECT,
        related_name="batches",
    )
    name = models.CharField(max_length=120)
    code = models.CharField(max_length=60)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    capacity = models.IntegerField(null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=BatchStatus.choices,
        default=BatchStatus.PLANNED,
    )

    class Meta:
        db_table = "batches"
        constraints = [
            models.UniqueConstraint(fields=["course", "code"], name="uq_batches_course_code"),
            models.CheckConstraint(
                condition=Q(capacity__isnull=True) | Q(capacity__gt=0),
                name="chk_batches_capacity_gt_zero",
            ),
            models.CheckConstraint(
                condition=(
                    Q(end_date__isnull=True)
                    | Q(start_date__isnull=True)
                    | Q(end_date__gte=models.F("start_date"))
                ),
                name="chk_batches_dates",
            ),
            models.CheckConstraint(
                condition=Q(status__in=BatchStatus.values),
                name="chk_batches_status",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.course.code}:{self.code}"


class ResourceAssignment(PublicIdModel):
    """Operational assignment of Instructor, TA, Moderator, or Coordinator to course/batch/section (Database.md 9.1)."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="resource_assignments",
    )
    assignment_role = models.ForeignKey(
        Role,
        on_delete=models.PROTECT,
        related_name="resource_assignments",
    )
    course = models.ForeignKey(
        Course,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="staff_assignments",
    )
    batch = models.ForeignKey(
        Batch,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="staff_assignments",
    )
    module = models.ForeignKey(
        CourseSection,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="staff_assignments",
    )
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="granted_resource_assignments",
    )
    start_at = models.DateTimeField(null=True, blank=True)
    end_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=ResourceAssignmentStatus.choices,
        default=ResourceAssignmentStatus.ACTIVE,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    revoked_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "resource_assignments"
        constraints = [
            models.CheckConstraint(
                condition=Q(course__isnull=False) | Q(batch__isnull=False) | Q(module__isnull=False),
                name="chk_res_assign_target_present",
            ),
            models.CheckConstraint(
                condition=Q(status__in=ResourceAssignmentStatus.values),
                name="chk_res_assign_status",
            ),
            models.CheckConstraint(
                condition=(
                    Q(end_at__isnull=True)
                    | Q(start_at__isnull=True)
                    | Q(end_at__gt=models.F("start_at"))
                ),
                name="chk_res_assign_dates",
            ),
            models.UniqueConstraint(
                fields=["user", "assignment_role", "course", "batch", "module"],
                condition=Q(status=ResourceAssignmentStatus.ACTIVE),
                name="uq_res_assign_active",
            ),
        ]
        indexes = [
            models.Index(fields=["user", "status", "end_at"], name="idx_res_assign_user_status"),
            models.Index(fields=["course", "assignment_role", "status"], name="idx_res_assign_course"),
            models.Index(fields=["batch", "assignment_role", "status"], name="idx_res_assign_batch"),
            models.Index(fields=["module", "assignment_role", "status"], name="idx_res_assign_module"),
        ]

    def __str__(self) -> str:
        return f"Assignment({self.user_id}, {self.assignment_role.code})"


class Enrollment(PublicIdModel, TimeStampedModel):
    """Student enrollment in a course and optional batch (Database.md 9.2)."""

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="enrollments",
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.PROTECT,
        related_name="enrollments",
    )
    batch = models.ForeignKey(
        Batch,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="enrollments",
    )
    enrollment_status = models.CharField(
        max_length=20,
        choices=EnrollmentStatus.choices,
        default=EnrollmentStatus.ACTIVE,
    )
    enrolled_at = models.DateTimeField(default=timezone.now)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="created_enrollments",
    )

    class Meta:
        db_table = "enrollments"
        constraints = [
            models.CheckConstraint(
                condition=Q(enrollment_status__in=EnrollmentStatus.values),
                name="chk_enrollments_status",
            ),
            models.UniqueConstraint(
                fields=["student", "course", "batch"],
                condition=Q(enrollment_status=EnrollmentStatus.ACTIVE, batch__isnull=False),
                name="uq_enrollment_active_with_batch",
            ),
            models.UniqueConstraint(
                fields=["student", "course"],
                condition=Q(enrollment_status=EnrollmentStatus.ACTIVE, batch__isnull=True),
                name="uq_enrollment_active_no_batch",
            ),
        ]
        indexes = [
            models.Index(fields=["student", "enrollment_status", "enrolled_at"], name="idx_enroll_student_status"),
            models.Index(fields=["course", "enrollment_status"], name="idx_enroll_course_status"),
            models.Index(fields=["batch", "enrollment_status"], name="idx_enroll_batch_status"),
        ]

    def __str__(self) -> str:
        return f"Enrollment({self.student_id} -> {self.course.code})"


class LessonProgress(TimeStampedModel):
    """Per-enrollment lesson progress record (Database.md Section 12)."""

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="lesson_progress",
    )
    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.PROTECT,
        related_name="student_progress",
    )
    enrollment = models.ForeignKey(
        Enrollment,
        on_delete=models.PROTECT,
        related_name="lesson_progress",
    )
    progress_status = models.CharField(
        max_length=20,
        choices=ProgressStatus.choices,
        default=ProgressStatus.IN_PROGRESS,
    )
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    last_accessed_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "lesson_progress"
        constraints = [
            models.UniqueConstraint(
                fields=["student", "lesson", "enrollment"],
                name="uq_lesson_progress_student_lesson_enroll",
            ),
            models.CheckConstraint(
                condition=Q(progress_status__in=ProgressStatus.values),
                name="chk_lesson_progress_status",
            ),
        ]
        indexes = [
            models.Index(fields=["student", "last_accessed_at"], name="idx_lp_student_accessed"),
            models.Index(fields=["enrollment", "progress_status"], name="idx_lp_enroll_status"),
            models.Index(fields=["lesson", "progress_status"], name="idx_lp_lesson_status"),
        ]
