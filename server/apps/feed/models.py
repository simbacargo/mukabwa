"""
Feed management: 5 feed categories, inventory, purchases, and daily
consumption logs per animal group.
"""

from datetime import date

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Sum


class FeedCategory(models.TextChoices):
    DAIRY = 'DAIRY', 'Dairy (Cows)'
    POULTRY = 'POULTRY', 'Poultry (Chickens & Ducks)'
    BULL = 'BULL', 'Bull Feed'
    PIG = 'PIG', 'Pig Feed'
    GENERAL = 'GENERAL', 'General / Other'


class FeedUnit(models.TextChoices):
    KG = 'KG', 'Kilograms'
    BAGS = 'BAGS', 'Bags (70 kg)'
    LITRES = 'LITRES', 'Litres'


class FeedStock(models.Model):
    """
    Current inventory snapshot for each feed category.
    Updated automatically whenever a purchase or consumption event is saved.
    """

    category = models.CharField(max_length=10, choices=FeedCategory.choices, unique=True)
    feed_name = models.CharField(max_length=150, help_text='Brand or product name')
    unit = models.CharField(max_length=10, choices=FeedUnit.choices, default=FeedUnit.KG)
    quantity_on_hand = models.DecimalField(
        max_digits=10, decimal_places=2, default=0,
        help_text='Current stock in selected units',
    )
    reorder_level = models.DecimalField(
        max_digits=10, decimal_places=2, default=0,
        help_text='Alert when stock falls below this level',
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['category']
        verbose_name = 'Feed Stock'
        verbose_name_plural = 'Feed Stocks'

    def __str__(self):
        return f"{self.get_category_display()} – {self.quantity_on_hand} {self.unit}"

    @property
    def is_low(self):
        return self.quantity_on_hand <= self.reorder_level

    @property
    def status_label(self):
        return 'Low Stock' if self.is_low else 'OK'


class FeedPurchase(models.Model):
    """A restocking event that adds to FeedStock."""

    category = models.CharField(max_length=10, choices=FeedCategory.choices)
    feed_name = models.CharField(max_length=150)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    unit = models.CharField(max_length=10, choices=FeedUnit.choices, default=FeedUnit.KG)
    cost_per_unit_tzs = models.PositiveIntegerField(help_text='Cost per unit in TZS')
    total_cost_tzs = models.PositiveIntegerField(editable=False, default=0)
    supplier = models.CharField(max_length=150, blank=True)
    purchase_date = models.DateField(default=date.today)
    notes = models.TextField(blank=True)
    recorded_by = models.ForeignKey(
        User,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='feed_purchases',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-purchase_date']
        verbose_name = 'Feed Purchase'
        verbose_name_plural = 'Feed Purchases'

    def __str__(self):
        return (
            f"{self.get_category_display()} – {self.quantity} {self.unit} "
            f"on {self.purchase_date:%d/%m/%Y}"
        )

    def save(self, *args, **kwargs):
        self.total_cost_tzs = int(self.quantity * self.cost_per_unit_tzs)
        super().save(*args, **kwargs)
        # Update FeedStock
        stock, _ = FeedStock.objects.get_or_create(
            category=self.category,
            defaults={'feed_name': self.feed_name, 'unit': self.unit},
        )
        stock.quantity_on_hand = models.F('quantity_on_hand') + self.quantity
        stock.save(update_fields=['quantity_on_hand', 'updated_at'])


class FeedConsumptionLog(models.Model):
    """Daily record of how much feed a particular group consumed."""

    category = models.CharField(max_length=10, choices=FeedCategory.choices)
    date = models.DateField(default=date.today, db_index=True)
    quantity_used = models.DecimalField(max_digits=10, decimal_places=2)
    unit = models.CharField(max_length=10, choices=FeedUnit.choices, default=FeedUnit.KG)
    animal_group_note = models.CharField(
        max_length=150, blank=True,
        help_text='e.g. "Pen A cows – 12 head"',
    )
    recorded_by = models.ForeignKey(
        User,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='feed_logs',
    )
    notes = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']
        verbose_name = 'Feed Consumption Log'
        verbose_name_plural = 'Feed Consumption Logs'

    def __str__(self):
        return (
            f"{self.get_category_display()} – {self.quantity_used} {self.unit} "
            f"on {self.date:%d/%m/%Y}"
        )

    def clean(self):
        try:
            stock = FeedStock.objects.get(category=self.category)
            if self.quantity_used > stock.quantity_on_hand:
                raise ValidationError({
                    'quantity_used': (
                        f'Not enough stock. Available: {stock.quantity_on_hand} {stock.unit}.'
                    )
                })
        except FeedStock.DoesNotExist:
            raise ValidationError({'category': 'No feed stock record found for this category.'})

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
        FeedStock.objects.filter(category=self.category).update(
            quantity_on_hand=models.F('quantity_on_hand') - self.quantity_used,
        )
