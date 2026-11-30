"""Assessments, bilingual questions, options, attempts, and answers (Phase 2; Database.md Section 13)."""
from django.conf import settings
from django.db import models
from django.db.models import Q

from apps.identity.models import LanguageCode
from apps.learning.models import Course, CourseSection, Lesson
from shared.models import PublicIdModel, TimeStampedModel

from .operations import Enrollment


class AssessmentType(models.TextChoices):
    QUIZ = "quiz", "Quiz"
    PRACTICE = "practice", "Practice"
    EXAM = "exam", "Examination"


class AssessmentStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    PUBLISHED = "published", "Published"
    ARCHIVED = "archived", "Archived"


class QuestionType(models.TextChoices):
    SINGLE_CHOICE = "single_choice", "Single Choice"
    MULTIPLE_CHOICE = "multiple_choice", "Multiple Choice"
    SHORT_ANSWER = "short_answer", "Short Answer"
    LONG_ANSWER = "long_answer", "Long Answer"


class AttemptStatus(models.TextChoices):
    IN_PROGRESS = "in_progress", "In Progress"
    SUBMITTED = "submitted", "Submitted"
    GRADED = "graded", "Graded"
    EXPIRED = "expired", "Expired"


class Assessment(PublicIdModel, TimeStampedModel):
    """Quiz, practice, or examination attached to course/section/lesson."""

    course = models.ForeignKey(
        Course,
        on_delete=models.PROTECT,
        related_name="assessments",
    )
    section = models.ForeignKey(
        CourseSection,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="assessments",
    )
    lesson = models.ForeignKey(
        Lesson,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="assessments",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_assessments",
    )
    assessment_type = models.CharField(max_length=20, choices=AssessmentType.choices)
    status = models.CharField(
        max_length=20,
        choices=AssessmentStatus.choices,
        default=AssessmentStatus.DRAFT,
    )
    total_marks = models.DecimalField(max_digits=8, decimal_places=2)
    pass_marks = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    duration_minutes = models.SmallIntegerField(null=True, blank=True)
    max_attempts = models.SmallIntegerField(null=True, blank=True)
    available_from = models.DateTimeField(null=True, blank=True)
    available_until = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "assessments"
        constraints = [
            models.CheckConstraint(
                condition=Q(assessment_type__in=AssessmentType.values),
                name="chk_assessments_type",
            ),
            models.CheckConstraint(
                condition=Q(status__in=AssessmentStatus.values),
                name="chk_assessments_status",
            ),
            models.CheckConstraint(
                condition=Q(total_marks__gte=0),
                name="chk_assessments_total_marks",
            ),
        ]
        indexes = [
            models.Index(fields=["course", "status"], name="idx_assess_course_status"),
            models.Index(fields=["available_from", "available_until"], name="idx_assess_window"),
        ]


class AssessmentTranslation(models.Model):
    """Bilingual assessment title and instructions."""

    assessment = models.ForeignKey(
        Assessment,
        on_delete=models.CASCADE,
        related_name="translations",
    )
    language_code = models.CharField(max_length=5, choices=LanguageCode.choices)
    title = models.CharField(max_length=180)
    instructions = models.TextField(null=True, blank=True)

    class Meta:
        db_table = "assessment_translations"
        constraints = [
            models.UniqueConstraint(fields=["assessment", "language_code"], name="uq_assess_trans_lang"),
            models.CheckConstraint(
                condition=Q(language_code__in=LanguageCode.values),
                name="chk_assess_trans_lang",
            ),
        ]


class AssessmentQuestion(models.Model):
    """Question belonging to an assessment."""

    assessment = models.ForeignKey(
        Assessment,
        on_delete=models.CASCADE,
        related_name="questions",
    )
    question_type = models.CharField(max_length=30, choices=QuestionType.choices)
    display_order = models.SmallIntegerField()
    marks = models.DecimalField(max_digits=8, decimal_places=2)
    is_required = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "assessment_questions"
        ordering = ["display_order", "id"]
        constraints = [
            models.CheckConstraint(
                condition=Q(question_type__in=QuestionType.values),
                name="chk_assess_q_type",
            ),
            models.CheckConstraint(
                condition=Q(marks__gte=0),
                name="chk_assess_q_marks",
            ),
        ]


class QuestionTranslation(models.Model):
    """Bilingual question prompt and explanation."""

    question = models.ForeignKey(
        AssessmentQuestion,
        on_delete=models.CASCADE,
        related_name="translations",
    )
    language_code = models.CharField(max_length=5, choices=LanguageCode.choices)
    question_text = models.TextField()
    explanation = models.TextField(null=True, blank=True)

    class Meta:
        db_table = "question_translations"
        constraints = [
            models.UniqueConstraint(fields=["question", "language_code"], name="uq_q_trans_lang"),
            models.CheckConstraint(
                condition=Q(language_code__in=LanguageCode.values),
                name="chk_q_trans_lang",
            ),
        ]


class QuestionOption(models.Model):
    """Answer option for choice-based questions."""

    question = models.ForeignKey(
        AssessmentQuestion,
        on_delete=models.CASCADE,
        related_name="options",
    )
    display_order = models.SmallIntegerField()
    is_correct = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "question_options"
        ordering = ["display_order", "id"]


class QuestionOptionTranslation(models.Model):
    """Bilingual text for a QuestionOption."""

    option = models.ForeignKey(
        QuestionOption,
        on_delete=models.CASCADE,
        related_name="translations",
    )
    language_code = models.CharField(max_length=5, choices=LanguageCode.choices)
    option_text = models.TextField()

    class Meta:
        db_table = "question_option_translations"
        constraints = [
            models.UniqueConstraint(fields=["option", "language_code"], name="uq_qopt_trans_lang"),
            models.CheckConstraint(
                condition=Q(language_code__in=LanguageCode.values),
                name="chk_qopt_trans_lang",
            ),
        ]


class AssessmentAttempt(PublicIdModel):
    """Student attempt on an assessment."""

    assessment = models.ForeignKey(
        Assessment,
        on_delete=models.PROTECT,
        related_name="attempts",
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="assessment_attempts",
    )
    enrollment = models.ForeignKey(
        Enrollment,
        on_delete=models.PROTECT,
        related_name="assessment_attempts",
    )
    attempt_number = models.SmallIntegerField()
    started_at = models.DateTimeField(auto_now_add=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    attempt_status = models.CharField(
        max_length=20,
        choices=AttemptStatus.choices,
        default=AttemptStatus.IN_PROGRESS,
    )
    score = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    passed = models.BooleanField(null=True, blank=True)

    class Meta:
        db_table = "assessment_attempts"
        constraints = [
            models.UniqueConstraint(
                fields=["assessment", "student", "attempt_number"],
                name="uq_assess_attempt_num",
            ),
            models.CheckConstraint(
                condition=Q(attempt_status__in=AttemptStatus.values),
                name="chk_assess_attempt_status",
            ),
        ]


class AttemptAnswer(models.Model):
    """Student answer to a single question within an AssessmentAttempt."""

    attempt = models.ForeignKey(
        AssessmentAttempt,
        on_delete=models.CASCADE,
        related_name="answers",
    )
    question = models.ForeignKey(
        AssessmentQuestion,
        on_delete=models.PROTECT,
        related_name="attempt_answers",
    )
    selected_option = models.ForeignKey(
        QuestionOption,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="single_selected_answers",
    )
    answer_text = models.TextField(null=True, blank=True)
    marks_awarded = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="reviewed_answers",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "attempt_answers"
        constraints = [
            models.UniqueConstraint(fields=["attempt", "question"], name="uq_attempt_answer_q"),
        ]


class AttemptAnswerOption(models.Model):
    """Junction table for multiple-selection question answers (Database.md 13.8)."""

    attempt_answer = models.ForeignKey(
        AttemptAnswer,
        on_delete=models.CASCADE,
        related_name="selected_options",
    )
    option = models.ForeignKey(
        QuestionOption,
        on_delete=models.PROTECT,
        related_name="multi_selected_answers",
    )

    class Meta:
        db_table = "attempt_answer_options"
        constraints = [
            models.UniqueConstraint(
                fields=["attempt_answer", "option"],
                name="uq_attempt_answer_options",
            ),
        ]
