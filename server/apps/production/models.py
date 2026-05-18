"""
Production models: daily milk yields (individual cow) and egg collection
(batch/flock level).
"""

from datetime import date

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Sum


class MilkingSession(models.TextChoices):
    MORNING = 'AM', 'Morning'
    EVENING = 'PM', 'Evening'
    MIDDAY = 'MD', 'Midday'


class MilkProductionQuerySet(models.QuerySet):
    def for_date(self, target_date):
        return self.filter(date=target_date)

    def total_liters(self):
        result = self.aggregate(total=Sum('liters'))
        return result['total'] or 0

    def for_cow(self, cow):
        return self.filter(cow=cow)


class MilkProductionManager(models.Manager):
    def get_queryset(self):
        return MilkProductionQuerySet(self.model, using=self._db)

    def today_total(self):
        return self.get_queryset().for_date(date.today()).total_liters()

    def for_date(self, target_date):
        return self.get_queryset().for_date(target_date)


class MilkProduction(models.Model):
    """
    One record = one milking session for one individual cow.
    A cow can have up to three records per day (AM / MD / PM).
    """

    cow = models.ForeignKey(
        'livestock.Animal',
        on_delete=models.CASCADE,
        related_name='milk_productions',
        limit_choices_to={
            'animal_type': 'COW',
            'gender': 'F',
            'status': 'ALIVE',
        },
    )
    date = models.DateField(default=date.today, db_index=True)
    session = models.CharField(
        max_length=2,
        choices=MilkingSession.choices,
        default=MilkingSession.MORNING,
    )
    liters = models.DecimalField(max_digits=6, decimal_places=2)
    recorded_by = models.ForeignKey(
        User,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='milk_records',
    )
    notes = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = MilkProductionManager()

    class Meta:
        unique_together = ['cow', 'date', 'session']
        ordering = ['-date', 'session']
        verbose_name = 'Milk Production Record'
        verbose_name_plural = 'Milk Production Records'

    def __str__(self):
        return (
            f"{self.cow.tag_number} – {self.get_session_display()} "
            f"{self.date:%d/%m/%Y} – {self.liters}L"
        )

    def clean(self):
        from apps.livestock.models import AnimalType, Gender, AnimalStatus
        if self.cow_id:
            cow = self.cow
            if cow.animal_type != AnimalType.COW:
                raise ValidationError({'cow': 'Only cows can have milk production records.'})
            if cow.gender != Gender.FEMALE:
                raise ValidationError({'cow': 'Only female cows can produce milk.'})
            if cow.status != AnimalStatus.ALIVE:
                raise ValidationError({'cow': 'Cannot log milk for a dead or sold cow.'})
        if self.liters is not None and self.liters <= 0:
            raise ValidationError({'liters': 'Liters must be greater than zero.'})

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)


# ---------------------------------------------------------------------------
# Egg production
# ---------------------------------------------------------------------------

class EggProductionQuerySet(models.QuerySet):
    def for_date(self, target_date):
        return self.filter(date=target_date)

    def total_eggs(self):
        result = self.aggregate(total=models.Sum('eggs_collected'))
        return result['total'] or 0


class EggProductionManager(models.Manager):
    def get_queryset(self):
        return EggProductionQuerySet(self.model, using=self._db)

    def today_total(self):
        return self.get_queryset().for_date(date.today()).total_eggs()


class EggProduction(models.Model):
    """
    One record = one day's egg collection for a poultry batch (Chickens or Ducks).
    """

    flock = models.ForeignKey(
        'livestock.Animal',
        on_delete=models.CASCADE,
        related_name='egg_productions',
        limit_choices_to={'animal_type__in': ['CHICKEN', 'DUCK'], 'status': 'ALIVE'},
    )
    date = models.DateField(default=date.today, db_index=True)
    eggs_collected = models.PositiveIntegerField()
    eggs_broken = models.PositiveIntegerField(default=0)
    recorded_by = models.ForeignKey(
        User,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='egg_records',
    )
    notes = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = EggProductionManager()

    class Meta:
        unique_together = ['flock', 'date']
        ordering = ['-date']
        verbose_name = 'Egg Production Record'
        verbose_name_plural = 'Egg Production Records'

    def __str__(self):
        return (
            f"{self.flock.tag_number} – {self.date:%d/%m/%Y} – "
            f"{self.eggs_collected} eggs ({self.eggs_broken} broken)"
        )

    @property
    def net_eggs(self):
        return self.eggs_collected - self.eggs_broken

    def clean(self):
        from apps.livestock.models import AnimalType, AnimalStatus
        if self.flock_id:
            if self.flock.animal_type not in (AnimalType.CHICKEN, AnimalType.DUCK):
                raise ValidationError({'flock': 'Only Chickens or Ducks can have egg production records.'})
            if self.flock.status != AnimalStatus.ALIVE:
                raise ValidationError({'flock': 'Cannot log eggs for a dead or sold flock.'})
        if self.eggs_broken > self.eggs_collected:
            raise ValidationError({'eggs_broken': 'Broken eggs cannot exceed total eggs collected.'})

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
