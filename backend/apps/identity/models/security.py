"""Authentication, session tracking, MFA, verification, invitations, and login telemetry (Database.md Section 15)."""
from django.conf import settings
from django.db import models
from django.db.models import Q

from shared.models import PublicIdModel

from .organization import Organization
from .rbac import Role


class VerificationPurpose(models.TextChoices):
    EMAIL_VERIFY = "email_verify", "Email Verification"
    PHONE_VERIFY = "phone_verify", "Phone Verification"
    PASSWORD_RESET = "password_reset", "Password Reset"
    STEP_UP_AUTH = "step_up_auth", "Step-Up Auth"


class MFAFactorType(models.TextChoices):
    TOTP = "totp", "Authenticator App (TOTP)"
    EMAIL_OTP = "email_otp", "Email OTP"


class InvitationStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    ACCEPTED = "accepted", "Accepted"
    EXPIRED = "expired", "Expired"
    REVOKED = "revoked", "Revoked"


class LoginEventType(models.TextChoices):
    LOGIN_SUCCESS = "login_success", "Login Success"
    LOGIN_FAILED = "login_failed", "Login Failed"
    LOGOUT = "logout", "Logout"
    TOKEN_REFRESH = "token_refresh", "Token Refresh"
    SESSION_REVOKED = "session_revoked", "Session Revoked"
    MFA_CHALLENGE = "mfa_challenge", "MFA Challenge"


class UserSession(PublicIdModel):
    """Tracked user sessions with hashed key (never stores raw tokens)."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sessions",
    )
    session_key_hash = models.CharField(max_length=64, unique=True)
    device_label = models.CharField(max_length=120, null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=500, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_seen_at = models.DateTimeField()
    expires_at = models.DateTimeField()
    revoked_at = models.DateTimeField(null=True, blank=True)
    revocation_reason = models.CharField(max_length=80, null=True, blank=True)

    class Meta:
        db_table = "user_sessions"
        indexes = [
            models.Index(fields=["user", "expires_at"], name="idx_sessions_user_expires"),
            models.Index(
                fields=["user", "last_seen_at"],
                condition=Q(revoked_at__isnull=True),
                name="idx_sessions_active_user",
            ),
        ]

    def __str__(self) -> str:
        return f"Session({self.user_id}, {self.public_id})"


class VerificationToken(models.Model):
    """Hashed one-time verification or password reset token."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="verification_tokens",
    )
    purpose = models.CharField(max_length=30, choices=VerificationPurpose.choices)
    token_hash = models.CharField(max_length=64, unique=True)
    destination = models.CharField(max_length=254)
    expires_at = models.DateTimeField()
    consumed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "verification_tokens"
        constraints = [
            models.CheckConstraint(
                condition=Q(purpose__in=VerificationPurpose.values),
                name="chk_verif_tokens_purpose",
            ),
        ]
        indexes = [
            models.Index(fields=["user", "purpose", "expires_at"], name="idx_verif_user_purpose"),
        ]


class MFAFactor(models.Model):
    """Encrypted MFA enrollment factor."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="mfa_factors",
    )
    factor_type = models.CharField(max_length=20, choices=MFAFactorType.choices)
    encrypted_secret = models.TextField(null=True, blank=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    is_primary = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    last_used_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "mfa_factors"
        constraints = [
            models.CheckConstraint(
                condition=Q(factor_type__in=MFAFactorType.values),
                name="chk_mfa_factors_type",
            ),
        ]


class MFARecoveryCode(models.Model):
    """Hashed single-use MFA recovery codes."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="mfa_recovery_codes",
    )
    code_hash = models.CharField(max_length=64)
    used_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "mfa_recovery_codes"
        constraints = [
            models.UniqueConstraint(
                fields=["user", "code_hash"],
                name="uq_mfa_recovery_user_hash",
            ),
        ]


class UserInvitation(PublicIdModel):
    """Controlled invitation for privileged or staff account provisioning."""

    email = models.EmailField(max_length=254)
    invited_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="sent_invitations",
    )
    role = models.ForeignKey(
        Role,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="invitations",
    )
    organization = models.ForeignKey(
        Organization,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="invitations",
    )
    token_hash = models.CharField(max_length=64, unique=True)
    invitation_status = models.CharField(
        max_length=20,
        choices=InvitationStatus.choices,
        default=InvitationStatus.PENDING,
    )
    expires_at = models.DateTimeField()
    accepted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="accepted_invitations",
    )
    accepted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "user_invitations"
        constraints = [
            models.CheckConstraint(
                condition=Q(invitation_status__in=InvitationStatus.values),
                name="chk_user_invitations_status",
            ),
        ]
        indexes = [
            models.Index(fields=["email", "invitation_status"], name="idx_invitations_email_status"),
        ]


class LoginEvent(models.Model):
    """Operational authentication telemetry (excludes secrets/OTPs/tokens)."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="login_events",
    )
    login_identifier_hash = models.CharField(max_length=64, null=True, blank=True)
    event_type = models.CharField(max_length=30, choices=LoginEventType.choices)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=500, null=True, blank=True)
    request_id = models.UUIDField(null=True, blank=True)
    occurred_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = "login_events"
        constraints = [
            models.CheckConstraint(
                condition=Q(event_type__in=LoginEventType.values),
                name="chk_login_events_type",
            ),
        ]
        indexes = [
            models.Index(fields=["user", "occurred_at"], name="idx_login_events_user_time"),
        ]
