"""Course catalog, translation, and classification junction models (Database.md 10.5 - 10.9)."""
from django.conf import settings
from django.db import models
from django.db.models import Q

from apps.identity.models import LanguageCode
from apps.platform.models import Asset
from shared.models import ArchivableModel, PublicIdModel, TimeStampedModel

from .taxonomy import CourseCategory, Subject, SubjectTopic


class CourseLevel(models.TextChoices):
    BEGINNER = "beginner", "Beginner"
    INTERMEDIATE = "intermediate", "Intermediate"
    ADVANCED = "advanced", "Advanced"
    MIXED = "mixed", "Mixed"


class CourseAccessType(models.TextChoices):
    FREE = "free", "Free"
    PREMIUM = "premium", "Premium"
    MIXED = "mixed", "Mixed"


class PublicationStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    REVIEW = "review", "In Review"
    PUBLISHED = "published", "Published"
    ARCHIVED = "archived", "Archived"


class Course(PublicIdModel, TimeStampedModel, ArchivableModel):
    """Canonical course entity (titles/descriptions reside in CourseTranslation)."""

    code = models.CharField(max_length=60, unique=True)
    slug = models.CharField(max_length=160, unique=True)
    primary_instructor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="primary_courses",
    )
    course_level = models.CharField(
        max_length=20,
        choices=CourseLevel.choices,
        default=CourseLevel.BEGINNER,
    )
    access_type = models.CharField(
        max_length=20,
        choices=CourseAccessType.choices,
        default=CourseAccessType.FREE,
    )
    publication_status = models.CharField(
        max_length=20,
        choices=PublicationStatus.choices,
        default=PublicationStatus.DRAFT,
    )
    estimated_duration_minutes = models.IntegerField(null=True, blank=True)
    thumbnail_asset = models.ForeignKey(
        Asset,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="course_thumbnails",
    )
    is_featured = models.BooleanField(default=False)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_courses",
    )
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "courses"
        constraints = [
            models.CheckConstraint(
                condition=Q(course_level__in=CourseLevel.values),
                name="chk_courses_level",
            ),
            models.CheckConstraint(
                condition=Q(access_type__in=CourseAccessType.values),
                name="chk_courses_access_type",
            ),
            models.CheckConstraint(
                condition=Q(publication_status__in=PublicationStatus.values),
                name="chk_courses_pub_status",
            ),
            models.CheckConstraint(
                condition=Q(estimated_duration_minutes__isnull=True) | Q(estimated_duration_minutes__gte=0),
                name="chk_courses_duration_non_neg",
            ),
        ]
        indexes = [
            models.Index(fields=["publication_status", "published_at"], name="idx_courses_pub_status"),
            models.Index(fields=["course_level", "access_type"], name="idx_courses_level_access"),
        ]

    def __str__(self) -> str:
        return f"{self.code} ({self.slug})"


class CourseTranslation(TimeStampedModel):
    """Independently editable Bengali/English course copy."""

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="translations",
    )
    language_code = models.CharField(max_length=5, choices=LanguageCode.choices)
    title = models.CharField(max_length=180)
    short_description = models.CharField(max_length=300, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    learning_outcomes = models.TextField(null=True, blank=True)

    class Meta:
        db_table = "course_translations"
        constraints = [
            models.UniqueConstraint(fields=["course", "language_code"], name="uq_course_trans_lang"),
            models.CheckConstraint(
                condition=Q(language_code__in=LanguageCode.values),
                name="chk_course_trans_lang",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.course.code} [{self.language_code}]"


class CourseSubject(models.Model):
    """Many-to-many junction linking Course to Subject."""

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="course_subjects",
    )
    subject = models.ForeignKey(
        Subject,
        on_delete=models.PROTECT,
        related_name="course_subjects",
    )
    is_primary = models.BooleanField(default=False)

    class Meta:
        db_table = "course_subjects"
        constraints = [
            models.UniqueConstraint(fields=["course", "subject"], name="uq_course_subjects"),
        ]


class CourseCategoryAssignment(models.Model):
    """Many-to-many junction linking Course to CourseCategory."""

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="category_assignments",
    )
    category = models.ForeignKey(
        CourseCategory,
        on_delete=models.PROTECT,
        related_name="course_assignments",
    )

    class Meta:
        db_table = "course_category_assignments"
        constraints = [
            models.UniqueConstraint(fields=["course", "category"], name="uq_course_cat_assign"),
        ]


class CourseTopicAssignment(models.Model):
    """Many-to-many junction linking Course to SubjectTopic."""

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="topic_assignments",
    )
    topic = models.ForeignKey(
        SubjectTopic,
        on_delete=models.PROTECT,
        related_name="course_assignments",
    )

    class Meta:
        db_table = "course_topic_assignments"
        constraints = [
            models.UniqueConstraint(fields=["course", "topic"], name="uq_course_topic_assign"),
        ]
