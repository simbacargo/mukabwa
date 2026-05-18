"""
Veterinary: doctor/vet visits with multi-animal treatment records.
"""

from datetime import date

from django.contrib.auth.models import User
from django.db import models


class VetVisit(models.Model):
    doctor_name = models.CharField(max_length=150)
    clinic_or_organisation = models.CharField(max_length=150, blank=True)
    visit_date = models.DateField(default=date.today, db_index=True)
    reason = models.CharField(max_length=255, help_text='Primary reason for the visit')
    diagnosis = models.TextField(blank=True)
    recommendation = models.TextField(blank=True)
    follow_up_required = models.BooleanField(default=False)
    follow_up_date = models.DateField(null=True, blank=True)
    total_cost_tzs = models.PositiveIntegerField(default=0, help_text='Total vet bill in TZS')
    payment_method = models.CharField(
        max_length=10,
        choices=[('CASH', 'Cash'), ('MOBILE', 'Mobile Money'), ('BANK', 'Bank')],
        default='CASH',
    )
    notes = models.TextField(blank=True)
    recorded_by = models.ForeignKey(
        User,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='vet_visits_recorded',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # M2M to Animal via VetVisitAnimal through-model
    animals_treated = models.ManyToManyField(
        'livestock.Animal',
        through='VetVisitAnimal',
        related_name='vet_visits',
        blank=True,
    )

    class Meta:
        ordering = ['-visit_date']
        verbose_name = 'Vet Visit'
        verbose_name_plural = 'Vet Visits'

    def __str__(self):
        return f"Dr {self.doctor_name} – {self.visit_date:%d/%m/%Y} – {self.reason[:50]}"

    @property
    def is_follow_up_due(self):
        if self.follow_up_required and self.follow_up_date:
            return self.follow_up_date <= date.today()
        return False


class VetVisitAnimal(models.Model):
    """Through model: which animals were treated and what was done."""

    vet_visit = models.ForeignKey(VetVisit, on_delete=models.CASCADE, related_name='treatment_details')
    animal = models.ForeignKey(
        'livestock.Animal',
        on_delete=models.CASCADE,
        related_name='treatment_records',
    )
    condition = models.CharField(max_length=255, blank=True)
    treatment_given = models.TextField(blank=True)
    medication_used = models.CharField(max_length=255, blank=True)
    dosage = models.CharField(max_length=100, blank=True)
    cost_tzs = models.PositiveIntegerField(default=0, help_text='Cost attributed to this animal in TZS')
    outcome = models.CharField(max_length=255, blank=True)

    class Meta:
        unique_together = ['vet_visit', 'animal']
        verbose_name = 'Treatment Detail'
        verbose_name_plural = 'Treatment Details'

    def __str__(self):
        return f"{self.animal} – {self.vet_visit.visit_date:%d/%m/%Y}"
