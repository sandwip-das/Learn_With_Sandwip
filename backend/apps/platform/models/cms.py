"""CMS pages, page sections, and site configuration models (Database.md 17.4 - 17.7)."""
from django.db import models
from django.db.models import Q

from apps.identity.models import LanguageCode
from shared.models import PublicIdModel, TimeStampedModel

from .media import Asset


class PageStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    PUBLISHED = "published", "Published"
    ARCHIVED = "archived", "Archived"


class SiteConfiguration(TimeStampedModel):
    """Singleton/environment-aware site branding and policy configuration."""

    site_code = models.CharField(max_length=40, unique=True, default="default")
    site_name_en = models.CharField(max_length=150, default="Learn With Sandwip")
    site_name_bn = models.CharField(max_length=150, default="লার্ন উইথ সন্দ্বীপ")
    tagline_en = models.CharField(max_length=255, blank=True, default="")
    tagline_bn = models.CharField(max_length=255, blank=True, default="")
    logo_asset = models.ForeignKey(
        Asset,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="site_logos",
    )
    support_email = models.EmailField(max_length=254, blank=True, default="")
    default_language = models.CharField(
        max_length=5,
        choices=LanguageCode.choices,
        default=LanguageCode.ENGLISH,
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "site_configurations"
        constraints = [
            models.CheckConstraint(
                condition=Q(default_language__in=LanguageCode.values),
                name="chk_site_config_default_lang",
            ),
        ]

    def __str__(self) -> str:
        return self.site_name_en


class SitePage(PublicIdModel, TimeStampedModel):
    """Backend-managed public website page."""

    page_code = models.CharField(max_length=80, unique=True)
    page_status = models.CharField(
        max_length=20,
        choices=PageStatus.choices,
        default=PageStatus.DRAFT,
    )

    class Meta:
        db_table = "site_pages"
        constraints = [
            models.CheckConstraint(
                condition=Q(page_status__in=PageStatus.values),
                name="chk_site_pages_status",
            ),
        ]

    def __str__(self) -> str:
        return self.page_code


class PageTranslation(models.Model):
    """Bilingual page metadata and SEO fields."""

    page = models.ForeignKey(
        SitePage,
        on_delete=models.CASCADE,
        related_name="translations",
    )
    language_code = models.CharField(max_length=5, choices=LanguageCode.choices)
    title = models.CharField(max_length=180)
    slug = models.CharField(max_length=180)
    meta_title = models.CharField(max_length=180, null=True, blank=True)
    meta_description = models.CharField(max_length=300, null=True, blank=True)

    class Meta:
        db_table = "page_translations"
        constraints = [
            models.UniqueConstraint(fields=["page", "language_code"], name="uq_page_trans_page_lang"),
            models.UniqueConstraint(fields=["language_code", "slug"], name="uq_page_trans_lang_slug"),
            models.CheckConstraint(
                condition=Q(language_code__in=LanguageCode.values),
                name="chk_page_trans_lang",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.page.page_code} [{self.language_code}]"


class PageSection(models.Model):
    """Structured section within a SitePage."""

    page = models.ForeignKey(
        SitePage,
        on_delete=models.CASCADE,
        related_name="sections",
    )
    section_type = models.CharField(max_length=40)
    display_order = models.SmallIntegerField(default=0)
    asset = models.ForeignKey(
        Asset,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="page_sections",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "page_sections"
        ordering = ["display_order", "id"]

    def __str__(self) -> str:
        return f"{self.page.page_code}:{self.section_type}#{self.display_order}"


class PageSectionTranslation(models.Model):
    """Bilingual heading, body, and CTA for a PageSection."""

    page_section = models.ForeignKey(
        PageSection,
        on_delete=models.CASCADE,
        related_name="translations",
    )
    language_code = models.CharField(max_length=5, choices=LanguageCode.choices)
    heading = models.CharField(max_length=180, null=True, blank=True)
    body = models.TextField(null=True, blank=True)
    call_to_action_label = models.CharField(max_length=80, null=True, blank=True)
    call_to_action_url = models.CharField(max_length=500, null=True, blank=True)

    class Meta:
        db_table = "page_section_translations"
        constraints = [
            models.UniqueConstraint(
                fields=["page_section", "language_code"],
                name="uq_page_sec_trans_lang",
            ),
            models.CheckConstraint(
                condition=Q(language_code__in=LanguageCode.values),
                name="chk_page_sec_trans_lang",
            ),
        ]
