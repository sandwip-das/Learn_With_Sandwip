"""Multi-domain taxonomy models with bilingual translations (Database.md 10.1 - 10.4 + Database_Recommended.md)."""
from django.db import models
from django.db.models import Q

from apps.identity.models import LanguageCode
from apps.platform.models import Asset
from shared.models import PublicIdModel, TimeStampedModel


class LearningDomain(PublicIdModel, TimeStampedModel):
    """Top-level academic/technical domains (CS, Physics, Nanotechnology, Aviation, Languages, etc.)."""

    code = models.CharField(max_length=60, unique=True)
    name = models.CharField(max_length=120)
    description = models.TextField(null=True, blank=True)
    icon_asset = models.ForeignKey(
        Asset,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="domain_icons",
    )
    display_order = models.SmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "learning_domains"
        ordering = ["display_order", "name"]

    def __str__(self) -> str:
        return self.name


class LearningDomainTranslation(models.Model):
    """Bilingual label and description for LearningDomain."""

    domain = models.ForeignKey(
        LearningDomain,
        on_delete=models.CASCADE,
        related_name="translations",
    )
    language_code = models.CharField(max_length=5, choices=LanguageCode.choices)
    name = models.CharField(max_length=120)
    description = models.TextField(null=True, blank=True)

    class Meta:
        db_table = "learning_domain_translations"
        constraints = [
            models.UniqueConstraint(fields=["domain", "language_code"], name="uq_domain_trans_lang"),
            models.CheckConstraint(
                condition=Q(language_code__in=LanguageCode.values),
                name="chk_domain_trans_lang",
            ),
        ]


class Subject(PublicIdModel, TimeStampedModel):
    """Subject within a LearningDomain (e.g. Algorithms, Quantum Physics, German)."""

    domain = models.ForeignKey(
        LearningDomain,
        on_delete=models.PROTECT,
        related_name="subjects",
    )
    code = models.CharField(max_length=60, unique=True)
    name = models.CharField(max_length=120)
    description = models.TextField(null=True, blank=True)
    display_order = models.SmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "subjects"
        ordering = ["display_order", "name"]

    def __str__(self) -> str:
        return f"{self.domain.code}:{self.name}"


class SubjectTranslation(models.Model):
    """Bilingual label and description for Subject."""

    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name="translations",
    )
    language_code = models.CharField(max_length=5, choices=LanguageCode.choices)
    name = models.CharField(max_length=120)
    description = models.TextField(null=True, blank=True)

    class Meta:
        db_table = "subject_translations"
        constraints = [
            models.UniqueConstraint(fields=["subject", "language_code"], name="uq_subject_trans_lang"),
            models.CheckConstraint(
                condition=Q(language_code__in=LanguageCode.values),
                name="chk_subject_trans_lang",
            ),
        ]


class SubjectTopic(PublicIdModel, TimeStampedModel):
    """Hierarchical topic within a Subject."""

    subject = models.ForeignKey(
        Subject,
        on_delete=models.PROTECT,
        related_name="topics",
    )
    parent_topic = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="child_topics",
    )
    name = models.CharField(max_length=150)
    slug = models.CharField(max_length=160)
    description = models.TextField(null=True, blank=True)
    display_order = models.SmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "subject_topics"
        ordering = ["display_order", "name"]
        constraints = [
            models.UniqueConstraint(fields=["subject", "slug"], name="uq_subject_topics_slug"),
        ]

    def __str__(self) -> str:
        return f"{self.subject.code}/{self.slug}"


class SubjectTopicTranslation(models.Model):
    """Bilingual label and description for SubjectTopic."""

    topic = models.ForeignKey(
        SubjectTopic,
        on_delete=models.CASCADE,
        related_name="translations",
    )
    language_code = models.CharField(max_length=5, choices=LanguageCode.choices)
    name = models.CharField(max_length=150)
    description = models.TextField(null=True, blank=True)

    class Meta:
        db_table = "subject_topic_translations"
        constraints = [
            models.UniqueConstraint(fields=["topic", "language_code"], name="uq_topic_trans_lang"),
            models.CheckConstraint(
                condition=Q(language_code__in=LanguageCode.values),
                name="chk_topic_trans_lang",
            ),
        ]


class CourseCategory(PublicIdModel):
    """Catalog classification category."""

    name = models.CharField(max_length=100)
    slug = models.CharField(max_length=120, unique=True)
    description = models.TextField(null=True, blank=True)
    display_order = models.SmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "course_categories"
        ordering = ["display_order", "name"]

    def __str__(self) -> str:
        return self.name


class CourseCategoryTranslation(models.Model):
    """Bilingual label and description for CourseCategory."""

    category = models.ForeignKey(
        CourseCategory,
        on_delete=models.CASCADE,
        related_name="translations",
    )
    language_code = models.CharField(max_length=5, choices=LanguageCode.choices)
    name = models.CharField(max_length=100)
    description = models.TextField(null=True, blank=True)

    class Meta:
        db_table = "course_category_translations"
        constraints = [
            models.UniqueConstraint(fields=["category", "language_code"], name="uq_category_trans_lang"),
            models.CheckConstraint(
                condition=Q(language_code__in=LanguageCode.values),
                name="chk_category_trans_lang",
            ),
        ]
