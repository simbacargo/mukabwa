"""
Expenses: all operational costs with categorisation.
Also covers general purchases (equipment, inputs) not covered by feed or crop modules.
"""

from datetime import date

from django.contrib.auth.models import User
from django.db import models


class ExpenseCategory(models.TextChoices):
    STAFF_SALARY = 'SALARY', 'Staff Salary'
    VETERINARY = 'VET', 'Veterinary / Medical'
    FEED = 'FEED', 'Feed Purchase'
    SEEDS_INPUTS = 'SEEDS', 'Seeds & Crop Inputs'
    TRANSPORT = 'TRANSPORT', 'Transport'
    UTILITIES = 'UTILITIES', 'Utilities (Water / Electricity)'
    EQUIPMENT = 'EQUIPMENT', 'Equipment & Tools'
    REPAIRS = 'REPAIRS', 'Repairs & Maintenance'
    MARKETING = 'MARKETING', 'Marketing & Advertising'
    MISCELLANEOUS = 'MISC', 'Miscellaneous'


class PaymentMethod(models.TextChoices):
    CASH = 'CASH', 'Cash'
    MOBILE = 'MOBILE', 'Mobile Money'
    BANK = 'BANK', 'Bank Transfer'
    CREDIT = 'CREDIT', 'Credit / Owed'


class Expense(models.Model):
    category = models.CharField(max_length=15, choices=ExpenseCategory.choices)
    description = models.CharField(max_length=255)
    amount_tzs = models.PositiveIntegerField(help_text='Amount in TZS')
    expense_date = models.DateField(default=date.today, db_index=True)
    payment_method = models.CharField(
        max_length=10, choices=PaymentMethod.choices, default=PaymentMethod.CASH,
    )
    supplier_or_payee = models.CharField(max_length=150, blank=True)
    receipt_reference = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    recorded_by = models.ForeignKey(
        User,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='expenses_recorded',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-expense_date', '-created_at']
        verbose_name = 'Expense'
        verbose_name_plural = 'Expenses'

    def __str__(self):
        return (
            f"{self.get_category_display()} – {self.description} "
            f"– TZS {self.amount_tzs:,} ({self.expense_date:%d/%m/%Y})"
        )


class GeneralPurchase(models.Model):
    """
    Tracks non-feed, non-crop purchases: equipment, animal purchases (when not
    recorded via LifecycleEvent), supplies, etc.
    """

    class PurchaseCategory(models.TextChoices):
        ANIMAL = 'ANIMAL', 'Animal Purchase'
        EQUIPMENT = 'EQUIPMENT', 'Equipment / Tools'
        SUPPLIES = 'SUPPLIES', 'Farm Supplies'
        INFRASTRUCTURE = 'INFRA', 'Infrastructure / Construction'
        OTHER = 'OTHER', 'Other'

    category = models.CharField(max_length=15, choices=PurchaseCategory.choices)
    item_name = models.CharField(max_length=200)
    quantity = models.DecimalField(max_digits=10, decimal_places=2, default=1)
    unit = models.CharField(max_length=30, default='unit')
    unit_cost_tzs = models.PositiveIntegerField(help_text='Cost per unit in TZS')
    total_cost_tzs = models.PositiveIntegerField(editable=False, default=0)
    supplier = models.CharField(max_length=150, blank=True)
    purchase_date = models.DateField(default=date.today)
    payment_method = models.CharField(
        max_length=10, choices=PaymentMethod.choices, default=PaymentMethod.CASH,
    )
    notes = models.TextField(blank=True)
    recorded_by = models.ForeignKey(
        User,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='purchases_recorded',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-purchase_date']
        verbose_name = 'General Purchase'
        verbose_name_plural = 'General Purchases'

    def __str__(self):
        return (
            f"{self.item_name} × {self.quantity} "
            f"– TZS {self.total_cost_tzs:,} ({self.purchase_date:%d/%m/%Y})"
        )

    def save(self, *args, **kwargs):
        self.total_cost_tzs = int(self.quantity * self.unit_cost_tzs)
        super().save(*args, **kwargs)
