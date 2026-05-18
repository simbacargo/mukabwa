"""
Sales: all farm product sales with line items, payment tracking, and
automatic inventory signals (connected via post_save in apps.py ready()).
"""

from datetime import date

from django.contrib.auth.models import User
from django.db import models


class ProductType(models.TextChoices):
    MILK = 'MILK', 'Milk'
    EGGS = 'EGGS', 'Eggs'
    VEGETABLES = 'VEGETABLES', 'Vegetables'
    BULL = 'BULL', 'Bull (Live)'
    PIG = 'PIG', 'Pig (Live)'
    BROILER = 'BROILER', 'Broiler Chicken'
    DUCK = 'DUCK', 'Duck (Live)'
    GOAT = 'GOAT', 'Goat (Live)'
    OTHER = 'OTHER', 'Other'


class PaymentMethod(models.TextChoices):
    CASH = 'CASH', 'Cash'
    MOBILE = 'MOBILE', 'Mobile Money (M-Pesa / Tigo Pesa)'
    BANK = 'BANK', 'Bank Transfer'
    CREDIT = 'CREDIT', 'Credit (Owed)'


class Sale(models.Model):
    """
    One sale transaction (may have multiple line items).
    """

    sale_date = models.DateField(default=date.today, db_index=True)
    buyer_name = models.CharField(max_length=150, blank=True)
    buyer_phone = models.CharField(max_length=20, blank=True)
    payment_method = models.CharField(
        max_length=10, choices=PaymentMethod.choices, default=PaymentMethod.CASH,
    )
    total_amount_tzs = models.PositiveIntegerField(
        editable=False, default=0,
        help_text='Auto-calculated from line items',
    )
    amount_received_tzs = models.PositiveIntegerField(
        default=0, help_text='Amount actually received so far (TZS)',
    )
    notes = models.TextField(blank=True)
    recorded_by = models.ForeignKey(
        User,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='sales_recorded',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-sale_date', '-created_at']
        verbose_name = 'Sale'
        verbose_name_plural = 'Sales'

    def __str__(self):
        return (
            f"Sale #{self.pk} – {self.sale_date:%d/%m/%Y} "
            f"– TZS {self.total_amount_tzs:,}"
        )

    @property
    def balance_due_tzs(self):
        return self.total_amount_tzs - self.amount_received_tzs

    @property
    def is_paid(self):
        return self.amount_received_tzs >= self.total_amount_tzs

    def recalculate_total(self):
        total = self.items.aggregate(t=models.Sum('line_total_tzs'))['t'] or 0
        Sale.objects.filter(pk=self.pk).update(total_amount_tzs=total)
        self.total_amount_tzs = total


class SaleItem(models.Model):
    """One product line within a Sale."""

    sale = models.ForeignKey(Sale, on_delete=models.CASCADE, related_name='items')
    product_type = models.CharField(max_length=15, choices=ProductType.choices)
    description = models.CharField(max_length=255, blank=True)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    unit = models.CharField(max_length=30, default='unit', help_text='e.g. litres, trays, kg, head')
    unit_price_tzs = models.PositiveIntegerField(help_text='Price per unit in TZS')
    line_total_tzs = models.PositiveIntegerField(editable=False, default=0)

    # Optional link to a specific animal (for live animal sales)
    animal = models.ForeignKey(
        'livestock.Animal',
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='sale_items',
    )

    class Meta:
        verbose_name = 'Sale Item'
        verbose_name_plural = 'Sale Items'

    def __str__(self):
        return (
            f"{self.get_product_type_display()} × {self.quantity} {self.unit} "
            f"@ TZS {self.unit_price_tzs:,}"
        )

    def save(self, *args, **kwargs):
        self.line_total_tzs = int(self.quantity * self.unit_price_tzs)
        super().save(*args, **kwargs)
        self.sale.recalculate_total()
