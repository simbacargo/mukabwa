"""
Livestock models: individual animal tracking for Cows, Pigs, Goats and
batch/flock tracking for Chickens and Ducks.

Key design decisions:
- Single Animal table with a tracking_type discriminator keeps queries simple.
- CowManager and EarTagAlertManager are proper manager subclasses (not
  add_to_class) to avoid default-manager confusion.
- LifecycleEvent.save() mutates Animal.status automatically.
- All monetary fields are PositiveIntegerField (TZS has no cents in practice).
"""

from datetime import date, timedelta

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


# ---------------------------------------------------------------------------
# Choices
# ---------------------------------------------------------------------------

class AnimalType(models.TextChoices):
    COW = 'COW', 'Cow'
    PIG = 'PIG', 'Pig'
    GOAT = 'GOAT', 'Goat'
    CHICKEN = 'CHICKEN', 'Chicken'
    DUCK = 'DUCK', 'Duck'


class AnimalStatus(models.TextChoices):
    ALIVE = 'ALIVE', 'Alive'
    SOLD = 'SOLD', 'Sold'
    DEAD = 'DEAD', 'Dead'
    TRANSFERRED = 'TRANSFERRED', 'Transferred'


class Gender(models.TextChoices):
    MALE = 'M', 'Male'
    FEMALE = 'F', 'Female'


class TrackingType(models.TextChoices):
    INDIVIDUAL = 'INDIVIDUAL', 'Individual'
    BATCH = 'BATCH', 'Batch'


# ---------------------------------------------------------------------------
# Custom managers
# ---------------------------------------------------------------------------

class AnimalQuerySet(models.QuerySet):
    def alive(self):
        return self.filter(status=AnimalStatus.ALIVE)

    def of_type(self, animal_type):
        return self.filter(animal_type=animal_type)

    def cows(self):
        return self.filter(animal_type=AnimalType.COW)

    def ear_tag_due_today(self):
        """Cows born exactly 21 days ago that are still alive."""
        target = date.today() - timedelta(days=21)
        return self.filter(
            animal_type=AnimalType.COW,
            date_of_birth=target,
            status=AnimalStatus.ALIVE,
        )

    def ear_tag_overdue(self):
        """Cows whose 21-day window has passed (days 22–60) — still alive."""
        today = date.today()
        earliest_birth = today - timedelta(days=60)
        latest_birth = today - timedelta(days=22)
        return self.filter(
            animal_type=AnimalType.COW,
            date_of_birth__gte=earliest_birth,
            date_of_birth__lte=latest_birth,
            status=AnimalStatus.ALIVE,
        )

    def ear_tag_upcoming(self, days_ahead=7):
        """Cows whose 21-day date is within the next `days_ahead` days."""
        today = date.today()
        earliest_birth = today - timedelta(days=21)
        latest_birth = today - timedelta(days=21 - days_ahead)
        return self.filter(
            animal_type=AnimalType.COW,
            date_of_birth__gte=earliest_birth,
            date_of_birth__lte=latest_birth,
            status=AnimalStatus.ALIVE,
        )

    def lactating(self):
        return self.filter(animal_type=AnimalType.COW, is_lactating=True, status=AnimalStatus.ALIVE)


class AnimalManager(models.Manager):
    def get_queryset(self):
        return AnimalQuerySet(self.model, using=self._db)

    def alive(self):
        return self.get_queryset().alive()

    def ear_tag_due_today(self):
        return self.get_queryset().ear_tag_due_today()

    def ear_tag_overdue(self):
        return self.get_queryset().ear_tag_overdue()

    def ear_tag_upcoming(self, days_ahead=7):
        return self.get_queryset().ear_tag_upcoming(days_ahead)

    def lactating(self):
        return self.get_queryset().lactating()


# ---------------------------------------------------------------------------
# Animal
# ---------------------------------------------------------------------------

class Animal(models.Model):
    """
    Central model for every animal on the farm.

    Chickens and Ducks use BATCH tracking — one record represents a flock
    with batch_count / current_count.  Cows, Pigs and Goats are INDIVIDUAL
    — one record per head with full lineage support.
    """

    tag_number = models.CharField(max_length=50, unique=True, db_index=True)
    animal_type = models.CharField(max_length=10, choices=AnimalType.choices)
    tracking_type = models.CharField(
        max_length=10, choices=TrackingType.choices, default=TrackingType.INDIVIDUAL,
    )
    name = models.CharField(max_length=100, blank=True)
    gender = models.CharField(max_length=1, choices=Gender.choices, blank=True)
    breed = models.CharField(max_length=100, blank=True)

    # --- Dates ---
    date_of_birth = models.DateField(null=True, blank=True)
    date_of_purchase = models.DateField(null=True, blank=True)

    # --- Lineage (Cows primarily, optional for others) ---
    sire = models.ForeignKey(
        'self',
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='sire_offspring',
        verbose_name='Sire (Father)',
    )
    dam = models.ForeignKey(
        'self',
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='dam_offspring',
        verbose_name='Dam (Mother)',
    )

    # --- Financials (TZS) ---
    purchase_price = models.PositiveIntegerField(default=0, help_text='Purchase price in TZS')

    # --- Status ---
    status = models.CharField(max_length=15, choices=AnimalStatus.choices, default=AnimalStatus.ALIVE)

    # --- Batch fields (Chickens / Ducks) ---
    batch_count = models.PositiveIntegerField(
        default=1,
        help_text='Original number of animals in this batch',
    )
    current_count = models.PositiveIntegerField(
        default=1,
        help_text='Current surviving count in batch',
    )

    # --- Cow-specific ---
    is_lactating = models.BooleanField(default=False)
    weight_kg = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)

    # --- Photo ---
    photo = models.ImageField(upload_to='animals/', null=True, blank=True)

    # --- Location / notes ---
    location = models.CharField(max_length=150, blank=True, help_text='Pen or paddock name')
    notes = models.TextField(blank=True)

    # --- Audit ---
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        User,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='animals_created',
    )

    objects = AnimalManager()

    class Meta:
        ordering = ['animal_type', 'tag_number']
        indexes = [
            models.Index(fields=['animal_type', 'status']),
            models.Index(fields=['date_of_birth']),
            models.Index(fields=['status']),
        ]
        verbose_name = 'Animal'
        verbose_name_plural = 'Animals'

    def __str__(self):
        label = self.name or self.tag_number
        return f"{self.get_animal_type_display()} – {label}"

    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------

    def clean(self):
        errors = {}

        # Auto-assign tracking type from animal type
        if self.animal_type in (AnimalType.CHICKEN, AnimalType.DUCK):
            self.tracking_type = TrackingType.BATCH
        else:
            self.tracking_type = TrackingType.INDIVIDUAL
            # Individual animals: batch counts must equal 1
            self.batch_count = 1
            self.current_count = 1

        # Lineage type consistency
        if self.sire_id and self.sire.animal_type != self.animal_type:
            errors['sire'] = 'Sire must be the same animal type.'
        if self.dam_id and self.dam.animal_type != self.animal_type:
            errors['dam'] = 'Dam must be the same animal type.'

        # Gender logic for lineage
        if self.sire_id and self.sire.gender == Gender.FEMALE:
            errors['sire'] = 'Sire (father) must be male.'
        if self.dam_id and self.dam.gender == Gender.MALE:
            errors['dam'] = 'Dam (mother) must be female.'

        # Lactating only makes sense for female cows
        if self.is_lactating and (self.animal_type != AnimalType.COW or self.gender != Gender.FEMALE):
            errors['is_lactating'] = 'Only female cows can be marked as lactating.'

        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def age_days(self):
        if self.date_of_birth:
            return (date.today() - self.date_of_birth).days
        return None

    @property
    def age_display(self):
        days = self.age_days
        if days is None:
            return 'Unknown'
        if days < 30:
            return f'{days} day{"s" if days != 1 else ""}'
        if days < 365:
            months = days // 30
            return f'{months} month{"s" if months != 1 else ""}'
        years = days // 365
        months = (days % 365) // 30
        return f'{years}yr {"" if months == 0 else str(months) + "mo"}'.strip()

    @property
    def ear_tag_due_date(self):
        if self.animal_type == AnimalType.COW and self.date_of_birth:
            return self.date_of_birth + timedelta(days=21)
        return None

    @property
    def needs_ear_tagging(self):
        """Exactly on the 21-day date."""
        due = self.ear_tag_due_date
        return due is not None and due == date.today()

    @property
    def ear_tag_overdue(self):
        """21-day date has passed but animal is young enough to still flag."""
        due = self.ear_tag_due_date
        if due is None:
            return False
        age = self.age_days
        return due < date.today() and age is not None and age <= 60

    @property
    def ear_tag_days_remaining(self):
        due = self.ear_tag_due_date
        if due is None:
            return None
        return (due - date.today()).days


# ---------------------------------------------------------------------------
# Lifecycle events (Birth, Death, Sale, Purchase, Transfer)
# ---------------------------------------------------------------------------

class LifecycleEvent(models.Model):

    class EventType(models.TextChoices):
        BIRTH = 'BIRTH', 'Birth'
        DEATH = 'DEATH', 'Death (Mortality)'
        SALE = 'SALE', 'Sale'
        PURCHASE = 'PURCHASE', 'Purchase'
        TRANSFER = 'TRANSFER', 'Transfer'
        WEIGHT_CHECK = 'WEIGHT_CHECK', 'Weight Check'

    animal = models.ForeignKey(Animal, on_delete=models.CASCADE, related_name='lifecycle_events')
    event_type = models.CharField(max_length=15, choices=EventType.choices)
    event_date = models.DateField(default=date.today)

    # Financial (TZS)
    amount_tzs = models.PositiveIntegerField(default=0, help_text='Sale/purchase amount in TZS')

    # Death-specific
    cause_of_death = models.CharField(max_length=255, blank=True)
    value_loss_tzs = models.PositiveIntegerField(default=0, help_text='Estimated value loss in TZS')

    # Sale-specific
    buyer_name = models.CharField(max_length=150, blank=True)

    # Transfer-specific
    from_location = models.CharField(max_length=150, blank=True)
    to_location = models.CharField(max_length=150, blank=True)

    # Weight at event
    weight_kg = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)

    notes = models.TextField(blank=True)
    recorded_by = models.ForeignKey(
        User,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='lifecycle_events_recorded',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-event_date', '-created_at']
        verbose_name = 'Lifecycle Event'
        verbose_name_plural = 'Lifecycle Events'

    def __str__(self):
        return f"{self.animal} – {self.get_event_type_display()} on {self.event_date:%d/%m/%Y}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Keep Animal.status consistent with the latest event
        status_map = {
            self.EventType.DEATH: AnimalStatus.DEAD,
            self.EventType.SALE: AnimalStatus.SOLD,
            self.EventType.TRANSFER: AnimalStatus.TRANSFERRED,
        }
        new_status = status_map.get(self.event_type)
        if new_status:
            Animal.objects.filter(pk=self.animal_id).update(status=new_status)
        if self.event_type == self.EventType.TRANSFER and self.to_location:
            Animal.objects.filter(pk=self.animal_id).update(location=self.to_location)


# ---------------------------------------------------------------------------
# Vaccination records
# ---------------------------------------------------------------------------

class VaccinationRecord(models.Model):
    animal = models.ForeignKey(Animal, on_delete=models.CASCADE, related_name='vaccinations')
    vaccine_name = models.CharField(max_length=150)
    date_administered = models.DateField(default=date.today)
    dose = models.CharField(max_length=50, blank=True)
    administered_by = models.CharField(max_length=150, blank=True)
    next_due_date = models.DateField(null=True, blank=True)
    cost_tzs = models.PositiveIntegerField(default=0)
    batch_number = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    recorded_by = models.ForeignKey(
        User,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='vaccinations_recorded',
    )

    class Meta:
        ordering = ['-date_administered']
        verbose_name = 'Vaccination Record'
        verbose_name_plural = 'Vaccination Records'

    def __str__(self):
        return f"{self.animal} – {self.vaccine_name} ({self.date_administered:%d/%m/%Y})"


# ---------------------------------------------------------------------------
# Medication records
# ---------------------------------------------------------------------------

class MedicationRecord(models.Model):
    animal = models.ForeignKey(Animal, on_delete=models.CASCADE, related_name='medications')
    medication_name = models.CharField(max_length=150)
    date_administered = models.DateField(default=date.today)
    dosage = models.CharField(max_length=100, blank=True)
    condition_treated = models.CharField(max_length=255, blank=True)
    administered_by = models.CharField(max_length=150, blank=True)
    duration_days = models.PositiveSmallIntegerField(default=1)
    cost_tzs = models.PositiveIntegerField(default=0)
    withdrawal_period_days = models.PositiveSmallIntegerField(
        default=0,
        help_text='Milk/meat withdrawal period in days',
    )
    notes = models.TextField(blank=True)
    recorded_by = models.ForeignKey(
        User,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='medications_recorded',
    )

    class Meta:
        ordering = ['-date_administered']
        verbose_name = 'Medication Record'
        verbose_name_plural = 'Medication Records'

    def __str__(self):
        return f"{self.animal} – {self.medication_name} ({self.date_administered:%d/%m/%Y})"

    @property
    def withdrawal_end_date(self):
        if self.withdrawal_period_days:
            return self.date_administered + timedelta(days=self.withdrawal_period_days)
        return None

    @property
    def in_withdrawal(self):
        end = self.withdrawal_end_date
        return end is not None and date.today() <= end
