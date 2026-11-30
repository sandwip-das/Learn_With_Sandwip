"""Curriculum structure: sections, lessons, translations, and ordered content blocks (Database.md 10.10 - 10.13)."""
from django.db import models
from django.db.models import Q

from apps.identity.models import LanguageCode
from apps.platform.models import Asset
from shared.models import PublicIdModel, TimeStampedModel

from .course import Course, PublicationStatus


class LessonAccessType(models.TextChoices):
    FREE = "free", "Free"
    PREVIEW = "preview", "Preview"
    PREMIUM = "premium", "Premium"


class ContentBlockType(models.TextChoices):
    # Reconciled MVP structured blocks (Database.md + LMS_Requirements.md + Database_Recommended.md)
    TEXT = "text", "Text"
    HEADING = "heading", "Heading"
    PARAGRAPH = "paragraph", "Paragraph"
    RICH_TEXT = "rich_text", "Rich Text"
    ORDERED_LIST = "ordered_list", "Ordered List"
    UNORDERED_LIST = "unordered_list", "Unordered List"
    QUOTE_NOTE = "quote_note", "Quote / Note"
    MATH = "math", "Mathematical Content"
    IMAGE = "image", "Image"
    IMAGE_CAPTION = "image_caption", "Image with Caption"
    # Phase 2 / Future controlled renderer extension types
    VIDEO = "video", "Video (Future)"
    CODE_EXAMPLE = "code_example", "Code Example (Future)"
    DOWNLOADABLE_FILE = "downloadable_file", "Downloadable File (Future)"
    CALLOUT = "callout", "Callout (Future)"
    EMBED = "embed", "Embedded Resource (Future)"


TEXT_BLOCK_TYPES = [
    ContentBlockType.TEXT,
    ContentBlockType.HEADING,
    ContentBlockType.PARAGRAPH,
    ContentBlockType.RICH_TEXT,
    ContentBlockType.ORDERED_LIST,
    ContentBlockType.UNORDERED_LIST,
    ContentBlockType.QUOTE_NOTE,
    ContentBlockType.MATH,
    ContentBlockType.CODE_EXAMPLE,
    ContentBlockType.CALLOUT,
]

IMAGE_BLOCK_TYPES = [
    ContentBlockType.IMAGE,
    ContentBlockType.IMAGE_CAPTION,
]


class CourseSection(PublicIdModel, TimeStampedModel):
    """Course modules / chapters (Database.md 10.10)."""

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="sections",
    )
    title = models.CharField(max_length=180)
    description = models.TextField(null=True, blank=True)
    display_order = models.SmallIntegerField()
    publication_status = models.CharField(
        max_length=20,
        choices=PublicationStatus.choices,
        default=PublicationStatus.DRAFT,
    )

    class Meta:
        db_table = "course_sections"
        ordering = ["display_order", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["course", "display_order"],
                name="uq_course_sections_order",
            ),
            models.CheckConstraint(
                condition=Q(publication_status__in=PublicationStatus.values),
                name="chk_course_sections_pub_status",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.course.code} - {self.title}"


class CourseSectionTranslation(TimeStampedModel):
    """Bilingual translations for CourseSection (Database_Recommended.md gap resolution)."""

    section = models.ForeignKey(
        CourseSection,
        on_delete=models.CASCADE,
        related_name="translations",
    )
    language_code = models.CharField(max_length=5, choices=LanguageCode.choices)
    title = models.CharField(max_length=180)
    description = models.TextField(null=True, blank=True)

    class Meta:
        db_table = "course_section_translations"
        constraints = [
            models.UniqueConstraint(
                fields=["section", "language_code"],
                name="uq_course_sec_trans_lang",
            ),
            models.CheckConstraint(
                condition=Q(language_code__in=LanguageCode.values),
                name="chk_course_sec_trans_lang",
            ),
        ]


class Lesson(PublicIdModel, TimeStampedModel):
    """Lesson unit inside a CourseSection (Database.md 10.11)."""

    section = models.ForeignKey(
        CourseSection,
        on_delete=models.CASCADE,
        related_name="lessons",
    )
    slug = models.CharField(max_length=160)
    display_order = models.SmallIntegerField()
    access_type = models.CharField(
        max_length=20,
        choices=LessonAccessType.choices,
        default=LessonAccessType.FREE,
    )
    publication_status = models.CharField(
        max_length=20,
        choices=PublicationStatus.choices,
        default=PublicationStatus.DRAFT,
    )
    estimated_duration_minutes = models.SmallIntegerField(null=True, blank=True)
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "lessons"
        ordering = ["display_order", "id"]
        constraints = [
            models.UniqueConstraint(fields=["section", "slug"], name="uq_lessons_section_slug"),
            models.UniqueConstraint(fields=["section", "display_order"], name="uq_lessons_section_order"),
            models.CheckConstraint(
                condition=Q(access_type__in=LessonAccessType.values),
                name="chk_lessons_access_type",
            ),
            models.CheckConstraint(
                condition=Q(publication_status__in=PublicationStatus.values),
                name="chk_lessons_pub_status",
            ),
        ]
        indexes = [
            models.Index(fields=["publication_status"], name="idx_lessons_pub_status"),
        ]

    def __str__(self) -> str:
        return f"{self.section_id}:{self.slug}"


class LessonTranslation(TimeStampedModel):
    """Independently editable Bengali/English lesson metadata (Database.md 10.12)."""

    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name="translations",
    )
    language_code = models.CharField(max_length=5, choices=LanguageCode.choices)
    title = models.CharField(max_length=180)
    summary = models.CharField(max_length=300, null=True, blank=True)

    class Meta:
        db_table = "lesson_translations"
        constraints = [
            models.UniqueConstraint(fields=["lesson", "language_code"], name="uq_lesson_trans_lang"),
            models.CheckConstraint(
                condition=Q(language_code__in=LanguageCode.values),
                name="chk_lesson_trans_lang",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.lesson.slug} [{self.language_code}]"


class LessonContentBlock(TimeStampedModel):
    """Ordered structured content blocks per language version of a lesson (Database.md 10.13)."""

    lesson_translation = models.ForeignKey(
        LessonTranslation,
        on_delete=models.CASCADE,
        related_name="content_blocks",
    )
    block_type = models.CharField(max_length=25, choices=ContentBlockType.choices)
    display_order = models.SmallIntegerField()
    text_content = models.TextField(null=True, blank=True)
    asset = models.ForeignKey(
        Asset,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="lesson_blocks",
    )
    caption = models.CharField(max_length=300, null=True, blank=True)
    alt_text = models.CharField(max_length=250, null=True, blank=True)
    is_visible = models.BooleanField(default=True)

    class Meta:
        db_table = "lesson_content_blocks"
        ordering = ["display_order", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["lesson_translation", "display_order"],
                name="uq_lesson_blocks_order",
            ),
            models.CheckConstraint(
                condition=Q(block_type__in=ContentBlockType.values),
                name="chk_lesson_blocks_type",
            ),
            models.CheckConstraint(
                condition=~Q(block_type__in=TEXT_BLOCK_TYPES) | (Q(text_content__isnull=False) & ~Q(text_content="")),
                name="chk_lesson_blocks_text_required",
            ),
            models.CheckConstraint(
                condition=~Q(block_type__in=IMAGE_BLOCK_TYPES) | Q(asset__isnull=False),
                name="chk_lesson_blocks_asset_required",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.lesson_translation_id}#{self.display_order} ({self.block_type})"
