"""Dynamic backend-driven navigation models (Database.md 17.1 - 17.3)."""
from django.db import models
from django.db.models import Q

from apps.identity.models import LanguageCode, Permission
from shared.models import TimeStampedModel


class MenuAudience(models.TextChoices):
    GUEST = "guest", "Guest"
    AUTHENTICATED = "authenticated", "Authenticated"
    STUDENT = "student", "Student"
    STAFF = "staff", "Staff"
    ADMIN = "admin", "Administrator"


class SiteNavigationMenu(TimeStampedModel):
    """Named navigation container configured by backend."""

    code = models.CharField(max_length=60, unique=True)
    name = models.CharField(max_length=100)
    audience = models.CharField(
        max_length=20,
        choices=MenuAudience.choices,
        default=MenuAudience.GUEST,
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "site_navigation_menus"
        constraints = [
            models.CheckConstraint(
                condition=Q(audience__in=MenuAudience.values),
                name="chk_nav_menus_audience",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.name} ({self.audience})"


class NavigationItem(TimeStampedModel):
    """Nested navigation item optionally gated by an RBAC permission code."""

    menu = models.ForeignKey(
        SiteNavigationMenu,
        on_delete=models.CASCADE,
        related_name="items",
    )
    parent_item = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="children",
    )
    label = models.CharField(max_length=100)
    route_path = models.CharField(max_length=255, null=True, blank=True)
    external_url = models.CharField(max_length=500, null=True, blank=True)
    permission = models.ForeignKey(
        Permission,
        to_field="code",
        db_column="permission_code",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="navigation_items",
    )
    display_order = models.SmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "navigation_items"
        ordering = ["display_order", "id"]
        indexes = [
            models.Index(
                fields=["menu", "parent_item", "display_order"],
                name="idx_nav_menu_parent_order",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.menu.code}: {self.label}"


class NavigationItemTranslation(models.Model):
    """Bilingual label for each navigation item."""

    navigation_item = models.ForeignKey(
        NavigationItem,
        on_delete=models.CASCADE,
        related_name="translations",
    )
    language_code = models.CharField(max_length=5, choices=LanguageCode.choices)
    label = models.CharField(max_length=100)

    class Meta:
        db_table = "navigation_item_translations"
        constraints = [
            models.UniqueConstraint(
                fields=["navigation_item", "language_code"],
                name="uq_nav_item_lang",
            ),
            models.CheckConstraint(
                condition=Q(language_code__in=LanguageCode.values),
                name="chk_nav_item_trans_lang",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.navigation_item_id} [{self.language_code}]"
