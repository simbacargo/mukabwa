"""
Vegetable/crop enterprise: crop lifecycle, field activities, and input purchases.
"""

from datetime import date

from django.contrib.auth.models import User
from django.db import models


class CropStatus(models.TextChoices):
    GROWING = 'GROWING', 'Growing'
    HARVESTED = 'HARVESTED', 'Harvested'
    FAILED = 'FAILED', 'Failed / Lost'
    PLANNED = 'PLANNED', 'Planned'


class ActivityType(models.TextChoices):
    PLANTING = 'PLANTING', 'Planting'
    WEEDING = 'WEEDING', 'Weeding'
    TOP_DRESSING = 'TOPDRESS', 'Top Dressing'
    SPRAYING = 'SPRAYING', 'Insecticide / Pesticide Spraying'
    IRRIGATION = 'IRRIGATION', 'Irrigation'
    HARVESTING = 'HARVESTING', 'Harvesting'
    SOIL_PREP = 'SOIL_PREP', 'Soil Preparation'
    OTHER = 'OTHER', 'Other'


class VegetableCrop(models.Model):
    name = models.CharField(max_length=100, help_text='e.g. Tomatoes, Onions, Cabbage')
    variety = models.CharField(max_length=100, blank=True)
    field_section = models.CharField(max_length=100, help_text='e.g. Field A, Section 3')
    area_acres = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True,
        help_text='Area under cultivation in acres',
    )
    planting_date = models.DateField(null=True, blank=True)
    expected_harvest_date = models.DateField(null=True, blank=True)
    actual_harvest_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=15, choices=CropStatus.choices, default=CropStatus.PLANNED)

    # Yield (optional, filled at harvest)
    yield_kg = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True,
        help_text='Total harvest yield in kg',
    )
    revenue_tzs = models.PositiveIntegerField(
        default=0, help_text='Revenue from selling the harvest (TZS)',
    )

    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(
        User,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='crops_created',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-planting_date', 'name']
        verbose_name = 'Vegetable Crop'
        verbose_name_plural = 'Vegetable Crops'

    def __str__(self):
        return f"{self.name} – {self.field_section} ({self.get_status_display()})"

    @property
    def days_since_planting(self):
        if self.planting_date:
            return (date.today() - self.planting_date).days
        return None

    @property
    def days_to_harvest(self):
        if self.expected_harvest_date:
            delta = (self.expected_harvest_date - date.today()).days
            return delta
        return None


class CropActivity(models.Model):
    """
    Records any field operation on a crop: weeding, spraying, top-dressing, etc.
    """

    crop = models.ForeignKey(VegetableCrop, on_delete=models.CASCADE, related_name='activities')
    activity_type = models.CharField(max_length=15, choices=ActivityType.choices)
    activity_date = models.DateField(default=date.today)

    # Used for spraying
    chemical_name = models.CharField(max_length=150, blank=True, help_text='Insecticide / herbicide name')
    chemical_quantity = models.CharField(max_length=50, blank=True, help_text='e.g. 2 litres')

    # Used for top-dressing
    fertilizer_name = models.CharField(max_length=150, blank=True)
    fertilizer_quantity_kg = models.DecimalField(
        max_digits=8, decimal_places=2, null=True, blank=True,
    )

    cost_tzs = models.PositiveIntegerField(default=0, help_text='Labour + material cost in TZS')
    performed_by = models.CharField(max_length=150, blank=True, help_text='Worker or contractor name')
    notes = models.TextField(blank=True)
    recorded_by = models.ForeignKey(
        User,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='crop_activities_recorded',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-activity_date']
        verbose_name = 'Crop Activity'
        verbose_name_plural = 'Crop Activities'

    def __str__(self):
        return (
            f"{self.crop.name} – {self.get_activity_type_display()} "
            f"on {self.activity_date:%d/%m/%Y}"
        )


class CropInputPurchase(models.Model):
    """Seeds, fertilisers, chemicals bought for a specific crop."""

    class InputCategory(models.TextChoices):
        SEEDS = 'SEEDS', 'Seeds'
        FERTILIZER = 'FERTILIZER', 'Fertilizer'
        INSECTICIDE = 'INSECTICIDE', 'Insecticide / Pesticide'
        HERBICIDE = 'HERBICIDE', 'Herbicide'
        OTHER = 'OTHER', 'Other Input'

    crop = models.ForeignKey(
        VegetableCrop,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='input_purchases',
        help_text='Leave blank for general/unassigned inputs',
    )
    input_category = models.CharField(max_length=15, choices=InputCategory.choices)
    item_name = models.CharField(max_length=150)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    unit = models.CharField(max_length=30, default='kg')
    unit_cost_tzs = models.PositiveIntegerField(help_text='Cost per unit in TZS')
    total_cost_tzs = models.PositiveIntegerField(editable=False, default=0)
    supplier = models.CharField(max_length=150, blank=True)
    purchase_date = models.DateField(default=date.today)
    notes = models.TextField(blank=True)
    recorded_by = models.ForeignKey(
        User,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='crop_purchases_recorded',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-purchase_date']
        verbose_name = 'Crop Input Purchase'
        verbose_name_plural = 'Crop Input Purchases'

    def __str__(self):
        return (
            f"{self.get_input_category_display()} – {self.item_name} "
            f"× {self.quantity} {self.unit} ({self.purchase_date:%d/%m/%Y})"
        )

    def save(self, *args, **kwargs):
        self.total_cost_tzs = int(self.quantity * self.unit_cost_tzs)
        super().save(*args, **kwargs)
