"""User, student, staff profiles, education records, and learning interests."""
from django.conf import settings
from django.db import models
from django.db.models import Q

from shared.models import TimeStampedModel


class LanguageCode(models.TextChoices):
    ENGLISH = "en", "English"
    BENGALI = "bn", "Bengali"


class UserProfile(TimeStampedModel):
    """General profile fields shared across all users (Database.md 6.2)."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    # References platform.Asset by UUID to keep identity independent of platform.
    avatar_asset_public_id = models.UUIDField(null=True, blank=True)
    alternative_phone = models.CharField(max_length=20, null=True, blank=True)
    alternative_email = models.EmailField(max_length=254, null=True, blank=True)
    current_occupation = models.CharField(max_length=120, null=True, blank=True)
    address_line = models.CharField(max_length=255, null=True, blank=True)
    city = models.CharField(max_length=100, null=True, blank=True)
    postal_code = models.CharField(max_length=20, null=True, blank=True)
    country_code = models.CharField(max_length=2, null=True, blank=True)
    preferred_language = models.CharField(
        max_length=5,
        choices=LanguageCode.choices,
        default=LanguageCode.ENGLISH,
    )
    timezone = models.CharField(max_length=50, default="UTC")

    class Meta:
        db_table = "user_profiles"
        constraints = [
            models.CheckConstraint(
                condition=Q(preferred_language__in=LanguageCode.values),
                name="chk_user_profiles_preferred_language",
            ),
        ]

    def __str__(self) -> str:
        return f"Profile({self.user_id})"


class StudentProfile(TimeStampedModel):
    """Student-specific profile metadata (Database.md 6.3)."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="student_profile",
    )
    date_of_birth = models.DateField(null=True, blank=True)
    gender_code = models.CharField(max_length=20, null=True, blank=True)
    company_name = models.CharField(max_length=150, null=True, blank=True)
    skill_interest_summary = models.TextField(null=True, blank=True)

    class Meta:
        db_table = "student_profiles"

    def __str__(self) -> str:
        return f"StudentProfile({self.user_id})"


class StaffProfile(TimeStampedModel):
    """Instructor, TA, moderator, and administrative staff details (Database.md 6.4)."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="staff_profile",
    )
    company_name = models.CharField(max_length=150, null=True, blank=True)
    position_title = models.CharField(max_length=120, null=True, blank=True)
    employment_start_date = models.DateField(null=True, blank=True)
    employment_end_date = models.DateField(null=True, blank=True)
    is_currently_employed = models.BooleanField(default=False)
    job_description = models.TextField(null=True, blank=True)

    class Meta:
        db_table = "staff_profiles"
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(employment_end_date__isnull=True)
                    | Q(employment_start_date__isnull=True)
                    | Q(employment_end_date__gte=models.F("employment_start_date"))
                ),
                name="chk_staff_profiles_employment_dates",
            ),
        ]

    def __str__(self) -> str:
        return f"StaffProfile({self.user_id})"


class EducationRecord(models.Model):
    """Normalized academic qualification history for a user (Database.md 6.5)."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="education_records",
    )
    institution_name = models.CharField(max_length=180)
    qualification = models.CharField(max_length=120, null=True, blank=True)
    field_of_study = models.CharField(max_length=120, null=True, blank=True)
    start_year = models.SmallIntegerField(null=True, blank=True)
    end_year = models.SmallIntegerField(null=True, blank=True)
    result_summary = models.CharField(max_length=80, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "education_records"
        indexes = [
            models.Index(fields=["user", "end_year"], name="idx_edu_user_end_year"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(end_year__isnull=True)
                    | Q(start_year__isnull=True)
                    | Q(end_year__gte=models.F("start_year"))
                ),
                name="chk_education_records_years",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.institution_name} ({self.user_id})"


class UserInterest(models.Model):
    """Normalized student subject interests referencing learning.Subject by public_id."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="interests",
    )
    subject_public_id = models.UUIDField(db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "user_interests"
        constraints = [
            models.UniqueConstraint(
                fields=["user", "subject_public_id"],
                name="uq_user_interests_user_subject",
            ),
        ]

    def __str__(self) -> str:
        return f"Interest({self.user_id}, {self.subject_public_id})"
