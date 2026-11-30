"""Learner engagement and future extension models: Bookmark, Feedback, Certificate, Coding (Database.md Section 19)."""
from django.conf import settings
from django.db import models
from django.db.models import Q

from apps.learning.models import Course, Lesson
from apps.platform.models import Asset
from shared.models import PublicIdModel

from .operations import Enrollment


class CodingDifficulty(models.TextChoices):
    EASY = "easy", "Easy"
    MEDIUM = "medium", "Medium"
    HARD = "hard", "Hard"


class CodingExerciseStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    PUBLISHED = "published", "Published"
    ARCHIVED = "archived", "Archived"


class CodingExecutionStatus(models.TextChoices):
    QUEUED = "queued", "Queued"
    RUNNING = "running", "Running"
    PASSED = "passed", "Passed"
    FAILED = "failed", "Failed"
    ERROR = "error", "Execution Error"
    TIMED_OUT = "timed_out", "Timed Out"


class Bookmark(models.Model):
    """Learner lesson bookmark (LMS_Requirements.md MVP / Database.md 19.2)."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="bookmarks",
    )
    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name="bookmarks",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "bookmarks"
        constraints = [
            models.UniqueConstraint(fields=["user", "lesson"], name="uq_bookmarks_user_lesson"),
        ]


class ContentFeedback(models.Model):
    """Structured lesson rating and feedback (Database.md 19.3)."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="content_feedback",
    )
    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name="feedback",
    )
    rating = models.SmallIntegerField()
    feedback = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "content_feedback"
        constraints = [
            models.CheckConstraint(
                condition=Q(rating__gte=1, rating__lte=5),
                name="chk_content_feedback_rating_range",
            ),
        ]


class Certificate(PublicIdModel):
    """Issued course completion certificate (Future phase; Database.md 19.1)."""

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="certificates",
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.PROTECT,
        related_name="certificates",
    )
    enrollment = models.ForeignKey(
        Enrollment,
        on_delete=models.PROTECT,
        related_name="certificates",
    )
    certificate_number = models.CharField(max_length=80, unique=True)
    issued_at = models.DateTimeField()
    revoked_at = models.DateTimeField(null=True, blank=True)
    asset = models.ForeignKey(
        Asset,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="certificates",
    )

    class Meta:
        db_table = "certificates"


class CodingExercise(PublicIdModel):
    """Coding exercise metadata (Future phase; untrusted code never executes inside Django)."""

    course = models.ForeignKey(
        Course,
        on_delete=models.PROTECT,
        related_name="coding_exercises",
    )
    lesson = models.ForeignKey(
        Lesson,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="coding_exercises",
    )
    title = models.CharField(max_length=180)
    programming_language = models.CharField(max_length=40)
    difficulty = models.CharField(
        max_length=20,
        choices=CodingDifficulty.choices,
        default=CodingDifficulty.EASY,
    )
    status = models.CharField(
        max_length=20,
        choices=CodingExerciseStatus.choices,
        default=CodingExerciseStatus.DRAFT,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "coding_exercises"
        constraints = [
            models.CheckConstraint(
                condition=Q(difficulty__in=CodingDifficulty.values),
                name="chk_coding_ex_difficulty",
            ),
            models.CheckConstraint(
                condition=Q(status__in=CodingExerciseStatus.values),
                name="chk_coding_ex_status",
            ),
        ]


class CodingSubmission(PublicIdModel):
    """Coding exercise submission metadata executed via isolated external sandbox (Future phase)."""

    exercise = models.ForeignKey(
        CodingExercise,
        on_delete=models.PROTECT,
        related_name="submissions",
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="coding_submissions",
    )
    source_code = models.TextField()
    execution_status = models.CharField(
        max_length=30,
        choices=CodingExecutionStatus.choices,
        default=CodingExecutionStatus.QUEUED,
    )
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "coding_submissions"
        constraints = [
            models.CheckConstraint(
                condition=Q(execution_status__in=CodingExecutionStatus.values),
                name="chk_coding_sub_status",
            ),
        ]
