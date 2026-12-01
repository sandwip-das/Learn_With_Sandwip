"""Custom Django User model and manager for Learn With Sandwip."""
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.db.models import Q
from django.db.models.functions import Lower
from django.utils import timezone

from shared.models import PublicIdModel, TimeStampedModel


class AccountStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    ACTIVE = "active", "Active"
    INACTIVE = "inactive", "Inactive"
    SUSPENDED = "suspended", "Suspended"
    DEACTIVATED = "deactivated", "Deactivated"
    ARCHIVED = "archived", "Archived"


class UserManager(BaseUserManager):
    """Manager for custom identity.User supporting username, email, and E.164 phone."""

    def _normalize_optional_email(self, email: str | None) -> str | None:
        if not email:
            return None
        return self.normalize_email(email).strip().lower()

    def _normalize_optional_phone(self, phone_number: str | None) -> str | None:
        if not phone_number:
            return None
        cleaned = phone_number.strip()
        return cleaned or None

    def create_user(
        self,
        username: str,
        email: str | None = None,
        password: str | None = None,
        phone_number: str | None = None,
        **extra_fields,
    ):
        if not username or not username.strip():
            raise ValueError("A valid username is required.")
        if email and "@" in email and not email.rsplit("@", 1)[1].strip():
            raise ValueError("Email domain is required.")

        username = username.strip()
        normalized_email = self._normalize_optional_email(email)
        normalized_phone = self._normalize_optional_phone(phone_number)
        if normalized_email and self.model.objects.using(self._db).filter(email__iexact=normalized_email).exists():
            raise ValueError("A user with this email already exists.")

        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        extra_fields.setdefault("account_status", AccountStatus.ACTIVE)

        user = self.model(
            username=username,
            email=normalized_email,
            phone_number=normalized_phone,
            **extra_fields,
        )
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_superuser(
        self,
        username: str,
        email: str | None = None,
        password: str | None = None,
        **extra_fields,
    ):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("account_status", AccountStatus.ACTIVE)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")
        if not password:
            raise ValueError("Superuser must have a password.")

        return self.create_user(
            username=username,
            email=email,
            password=password,
            **extra_fields,
        )


class User(AbstractBaseUser, PermissionsMixin, PublicIdModel, TimeStampedModel):
    """Central authentication identity (Database.md Section 6.1)."""

    username = models.CharField(max_length=50, unique=True)
    email = models.EmailField(max_length=254, null=True, blank=True)
    phone_number = models.CharField(max_length=20, null=True, blank=True)

    first_name = models.CharField(max_length=150, blank=True, default="")
    last_name = models.CharField(max_length=150, blank=True, default="")

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    account_status = models.CharField(
        max_length=20,
        choices=AccountStatus.choices,
        default=AccountStatus.ACTIVE,
    )

    email_verified_at = models.DateTimeField(null=True, blank=True)
    phone_verified_at = models.DateTimeField(null=True, blank=True)
    date_joined = models.DateTimeField(default=timezone.now)

    objects = UserManager()

    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = ["email"]

    class Meta:
        db_table = "users"
        verbose_name = "User"
        verbose_name_plural = "Users"
        constraints = [
            models.UniqueConstraint(
                Lower("email"),
                condition=Q(email__isnull=False),
                name="uq_users_lower_email",
            ),
            models.UniqueConstraint(
                fields=["phone_number"],
                condition=Q(phone_number__isnull=False),
                name="uq_users_phone_number",
            ),
            models.CheckConstraint(
                condition=Q(account_status__in=AccountStatus.values),
                name="chk_users_account_status",
            ),
        ]
        indexes = [
            models.Index(fields=["account_status", "date_joined"], name="idx_users_status_joined"),
            models.Index(fields=["last_login"], name="idx_users_last_login"),
        ]

    def __str__(self) -> str:
        return self.username

    @property
    def can_authenticate(self) -> bool:
        """Blocked states must never authenticate."""
        return (
            self.is_active
            and self.account_status == AccountStatus.ACTIVE
        )

    def has_usable_password(self) -> bool:
        """Prevent blocked account states from authenticating through Django auth."""
        return self.can_authenticate and super().has_usable_password()
