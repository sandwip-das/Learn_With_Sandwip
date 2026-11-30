"""Double-entry accounting models: Chart of Accounts, Fiscal Periods, Journal Entries."""
from django.conf import settings
from django.db import models
from django.db.models import Q

from apps.commerce.models import PaymentTransaction
from shared.models import PublicIdModel, TimeStampedModel


class AccountType(models.TextChoices):
    ASSET = "asset", "Asset"
    LIABILITY = "liability", "Liability"
    EQUITY = "equity", "Equity"
    REVENUE = "revenue", "Revenue"
    EXPENSE = "expense", "Expense"


class NormalBalance(models.TextChoices):
    DEBIT = "debit", "Debit"
    CREDIT = "credit", "Credit"


class PeriodStatus(models.TextChoices):
    OPEN = "open", "Open"
    CLOSED = "closed", "Closed"
    LOCKED = "locked", "Locked"


class JournalEntryType(models.TextChoices):
    STANDARD = "standard", "Standard"
    ADJUSTMENT = "adjustment", "Adjustment"
    REVERSAL = "reversal", "Reversal"
    OPENING = "opening", "Opening Balance"
    CLOSING = "closing", "Period Closing"


class JournalEntryStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    POSTED = "posted", "Posted"
    REVERSED = "reversed", "Reversed"


class AccountGroup(PublicIdModel, TimeStampedModel):
    """Hierarchical grouping for Chart of Accounts."""

    code = models.CharField(max_length=40, unique=True)
    name = models.CharField(max_length=120)
    account_type = models.CharField(max_length=20, choices=AccountType.choices)
    normal_balance = models.CharField(max_length=10, choices=NormalBalance.choices)
    parent_group = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="child_groups",
    )

    class Meta:
        db_table = "finance_account_groups"
        constraints = [
            models.CheckConstraint(
                condition=Q(account_type__in=AccountType.values),
                name="chk_fin_acc_grp_type",
            ),
            models.CheckConstraint(
                condition=Q(normal_balance__in=NormalBalance.values),
                name="chk_fin_acc_grp_balance",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"


class ChartOfAccount(PublicIdModel, TimeStampedModel):
    """Ledger account within the Chart of Accounts."""

    group = models.ForeignKey(
        AccountGroup,
        on_delete=models.PROTECT,
        related_name="accounts",
    )
    parent_account = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="sub_accounts",
    )
    code = models.CharField(max_length=40, unique=True)
    name = models.CharField(max_length=150)
    currency_code = models.CharField(max_length=3, default="BDT")
    is_postable = models.BooleanField(default=True)
    is_system_account = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "finance_chart_of_accounts"
        ordering = ["code"]

    def __str__(self) -> str:
        return f"{self.code} {self.name}"


class FiscalYear(PublicIdModel, TimeStampedModel):
    """Fiscal year accounting boundary."""

    code = models.CharField(max_length=30, unique=True)
    name = models.CharField(max_length=80)
    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(
        max_length=20,
        choices=PeriodStatus.choices,
        default=PeriodStatus.OPEN,
    )

    class Meta:
        db_table = "finance_fiscal_years"
        constraints = [
            models.CheckConstraint(
                condition=Q(end_date__gt=models.F("start_date")),
                name="chk_fin_fy_dates",
            ),
            models.CheckConstraint(
                condition=Q(status__in=PeriodStatus.values),
                name="chk_fin_fy_status",
            ),
        ]

    def __str__(self) -> str:
        return self.name


class AccountingPeriod(PublicIdModel, TimeStampedModel):
    """Monthly or defined accounting period inside a FiscalYear."""

    fiscal_year = models.ForeignKey(
        FiscalYear,
        on_delete=models.PROTECT,
        related_name="periods",
    )
    name = models.CharField(max_length=80)
    period_number = models.SmallIntegerField()
    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(
        max_length=20,
        choices=PeriodStatus.choices,
        default=PeriodStatus.OPEN,
    )

    class Meta:
        db_table = "finance_accounting_periods"
        constraints = [
            models.UniqueConstraint(
                fields=["fiscal_year", "period_number"],
                name="uq_fin_period_fy_num",
            ),
            models.CheckConstraint(
                condition=Q(end_date__gte=models.F("start_date")),
                name="chk_fin_period_dates",
            ),
            models.CheckConstraint(
                condition=Q(status__in=PeriodStatus.values),
                name="chk_fin_period_status",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.fiscal_year.code} P{self.period_number}"


class JournalEntry(PublicIdModel, TimeStampedModel):
    """
    Immutable double-entry journal header.
    Posted entries cannot be edited or deleted; corrections use reversal entries.
    """

    entry_number = models.CharField(max_length=60, unique=True)
    accounting_period = models.ForeignKey(
        AccountingPeriod,
        on_delete=models.PROTECT,
        related_name="journal_entries",
    )
    entry_date = models.DateField()
    entry_type = models.CharField(
        max_length=20,
        choices=JournalEntryType.choices,
        default=JournalEntryType.STANDARD,
    )
    status = models.CharField(
        max_length=20,
        choices=JournalEntryStatus.choices,
        default=JournalEntryStatus.DRAFT,
    )
    description = models.TextField()
    idempotency_key = models.CharField(max_length=100, unique=True)
    source_reference = models.CharField(max_length=120, null=True, blank=True)
    payment_transaction = models.ForeignKey(
        PaymentTransaction,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="journal_entries",
    )
    reversed_entry = models.OneToOneField(
        "self",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="reversal_entry",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_journal_entries",
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="approved_journal_entries",
    )
    posted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "finance_journal_entries"
        constraints = [
            models.CheckConstraint(
                condition=Q(entry_type__in=JournalEntryType.values),
                name="chk_fin_je_type",
            ),
            models.CheckConstraint(
                condition=Q(status__in=JournalEntryStatus.values),
                name="chk_fin_je_status",
            ),
        ]
        indexes = [
            models.Index(fields=["entry_date", "status"], name="idx_fin_je_date_status"),
            models.Index(fields=["accounting_period", "status"], name="idx_fin_je_period_status"),
        ]

    def __str__(self) -> str:
        return f"{self.entry_number} ({self.status})"


class JournalEntryLine(models.Model):
    """Balanced debit/credit line item belonging to a JournalEntry."""

    journal_entry = models.ForeignKey(
        JournalEntry,
        on_delete=models.PROTECT,
        related_name="lines",
    )
    line_number = models.SmallIntegerField()
    account = models.ForeignKey(
        ChartOfAccount,
        on_delete=models.PROTECT,
        related_name="journal_lines",
    )
    debit_amount = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    credit_amount = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    currency_code = models.CharField(max_length=3, default="BDT")
    description = models.CharField(max_length=255, null=True, blank=True)

    class Meta:
        db_table = "finance_journal_entry_lines"
        ordering = ["line_number", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["journal_entry", "line_number"],
                name="uq_fin_je_line_num",
            ),
            models.CheckConstraint(
                condition=Q(debit_amount__gte=0) & Q(credit_amount__gte=0),
                name="chk_fin_je_line_non_neg",
            ),
            models.CheckConstraint(
                condition=(
                    (Q(debit_amount__gt=0) & Q(credit_amount=0))
                    | (Q(credit_amount__gt=0) & Q(debit_amount=0))
                ),
                name="chk_fin_je_line_single_side",
            ),
        ]
        indexes = [
            models.Index(fields=["account"], name="idx_fin_je_line_account"),
        ]
