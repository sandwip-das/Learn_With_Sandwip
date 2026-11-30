"""Banking, cash, vouchers, and bank reconciliation models."""
from django.conf import settings
from django.db import models
from django.db.models import Q

from apps.commerce.models import PaymentTransaction
from shared.models import PublicIdModel, TimeStampedModel

from .accounting import ChartOfAccount, JournalEntry


class VoucherStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    APPROVED = "approved", "Approved"
    POSTED = "posted", "Posted"
    CANCELLED = "cancelled", "Cancelled"


class ReconciliationStatus(models.TextChoices):
    IN_PROGRESS = "in_progress", "In Progress"
    RECONCILED = "reconciled", "Reconciled"
    LOCKED = "locked", "Locked"


class CashAccount(PublicIdModel, TimeStampedModel):
    """Physical/petty cash account mapped to a ChartOfAccount."""

    chart_of_account = models.ForeignKey(
        ChartOfAccount,
        on_delete=models.PROTECT,
        related_name="cash_accounts",
    )
    name = models.CharField(max_length=120)
    currency_code = models.CharField(max_length=3, default="BDT")
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "finance_cash_accounts"


class BankAccount(PublicIdModel, TimeStampedModel):
    """Institutional bank account mapped to a ChartOfAccount (stores masked account number only)."""

    chart_of_account = models.ForeignKey(
        ChartOfAccount,
        on_delete=models.PROTECT,
        related_name="bank_accounts",
    )
    bank_name = models.CharField(max_length=120)
    account_name = models.CharField(max_length=150)
    account_number_masked = models.CharField(max_length=40)
    branch_name = models.CharField(max_length=120, null=True, blank=True)
    currency_code = models.CharField(max_length=3, default="BDT")
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "finance_bank_accounts"


class ReceiptVoucher(PublicIdModel, TimeStampedModel):
    """Incoming receipt voucher (e.g., course fee, subscription settlement)."""

    voucher_number = models.CharField(max_length=60, unique=True)
    voucher_date = models.DateField()
    payer_name = models.CharField(max_length=150)
    payer_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="receipt_vouchers",
    )
    payment_transaction = models.ForeignKey(
        PaymentTransaction,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="receipt_vouchers",
    )
    cash_account = models.ForeignKey(
        CashAccount,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="receipt_vouchers",
    )
    bank_account = models.ForeignKey(
        BankAccount,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="receipt_vouchers",
    )
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    currency_code = models.CharField(max_length=3, default="BDT")
    status = models.CharField(
        max_length=20,
        choices=VoucherStatus.choices,
        default=VoucherStatus.DRAFT,
    )
    journal_entry = models.OneToOneField(
        JournalEntry,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="receipt_voucher",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_receipt_vouchers",
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="approved_receipt_vouchers",
    )

    class Meta:
        db_table = "finance_receipt_vouchers"
        constraints = [
            models.CheckConstraint(condition=Q(amount__gt=0), name="chk_fin_rv_amount_gt_zero"),
            models.CheckConstraint(condition=Q(status__in=VoucherStatus.values), name="chk_fin_rv_status"),
        ]


class PaymentVoucher(PublicIdModel, TimeStampedModel):
    """Outgoing payment voucher (e.g., instructor payout, vendor settlement)."""

    voucher_number = models.CharField(max_length=60, unique=True)
    voucher_date = models.DateField()
    payee_name = models.CharField(max_length=150)
    cash_account = models.ForeignKey(
        CashAccount,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="payment_vouchers",
    )
    bank_account = models.ForeignKey(
        BankAccount,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="payment_vouchers",
    )
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    currency_code = models.CharField(max_length=3, default="BDT")
    status = models.CharField(
        max_length=20,
        choices=VoucherStatus.choices,
        default=VoucherStatus.DRAFT,
    )
    journal_entry = models.OneToOneField(
        JournalEntry,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="payment_voucher",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_payment_vouchers",
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="approved_payment_vouchers",
    )

    class Meta:
        db_table = "finance_payment_vouchers"
        constraints = [
            models.CheckConstraint(condition=Q(amount__gt=0), name="chk_fin_pv_amount_gt_zero"),
            models.CheckConstraint(condition=Q(status__in=VoucherStatus.values), name="chk_fin_pv_status"),
        ]


class ExpenseVoucher(PublicIdModel, TimeStampedModel):
    """Operational expense voucher posted against an expense ChartOfAccount."""

    voucher_number = models.CharField(max_length=60, unique=True)
    voucher_date = models.DateField()
    expense_account = models.ForeignKey(
        ChartOfAccount,
        on_delete=models.PROTECT,
        related_name="expense_vouchers",
    )
    vendor_name = models.CharField(max_length=150)
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    currency_code = models.CharField(max_length=3, default="BDT")
    description = models.TextField(blank=True, default="")
    status = models.CharField(
        max_length=20,
        choices=VoucherStatus.choices,
        default=VoucherStatus.DRAFT,
    )
    journal_entry = models.OneToOneField(
        JournalEntry,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="expense_voucher",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_expense_vouchers",
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="approved_expense_vouchers",
    )

    class Meta:
        db_table = "finance_expense_vouchers"
        constraints = [
            models.CheckConstraint(condition=Q(amount__gt=0), name="chk_fin_ev_amount_gt_zero"),
            models.CheckConstraint(condition=Q(status__in=VoucherStatus.values), name="chk_fin_ev_status"),
        ]


class BankReconciliation(PublicIdModel, TimeStampedModel):
    """Bank statement vs general ledger reconciliation snapshot."""

    bank_account = models.ForeignKey(
        BankAccount,
        on_delete=models.PROTECT,
        related_name="reconciliations",
    )
    statement_date = models.DateField()
    statement_closing_balance = models.DecimalField(max_digits=14, decimal_places=2)
    ledger_closing_balance = models.DecimalField(max_digits=14, decimal_places=2)
    difference_amount = models.DecimalField(max_digits=14, decimal_places=2)
    status = models.CharField(
        max_length=20,
        choices=ReconciliationStatus.choices,
        default=ReconciliationStatus.IN_PROGRESS,
    )
    reconciled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="bank_reconciliations",
    )
    reconciled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "finance_bank_reconciliations"
        constraints = [
            models.UniqueConstraint(
                fields=["bank_account", "statement_date"],
                name="uq_fin_bank_recon_date",
            ),
            models.CheckConstraint(
                condition=Q(status__in=ReconciliationStatus.values),
                name="chk_fin_bank_recon_status",
            ),
        ]
