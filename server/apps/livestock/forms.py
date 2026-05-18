from django import forms
from .models import Animal, LifecycleEvent, VaccinationRecord, MedicationRecord, AnimalType, Gender


class AnimalForm(forms.ModelForm):
    class Meta:
        model = Animal
        fields = [
            'tag_number', 'animal_type', 'name', 'gender', 'breed',
            'date_of_birth', 'date_of_purchase', 'purchase_price',
            'sire', 'dam', 'is_lactating', 'weight_kg', 'location',
            'batch_count', 'current_count', 'photo', 'notes',
        ]
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'date_of_purchase': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Restrict sire/dam choices to same type — filtered dynamically via JS;
        # here we pre-filter to individual animals only
        self.fields['sire'].queryset = Animal.objects.filter(
            gender=Gender.MALE, status='ALIVE',
        ).exclude(animal_type__in=[AnimalType.CHICKEN, AnimalType.DUCK])
        self.fields['dam'].queryset = Animal.objects.filter(
            gender=Gender.FEMALE, status='ALIVE',
        ).exclude(animal_type__in=[AnimalType.CHICKEN, AnimalType.DUCK])


class QuickBirthForm(forms.ModelForm):
    """Minimal form used in the HTMX quick-birth panel."""

    class Meta:
        model = Animal
        fields = ['tag_number', 'animal_type', 'gender', 'date_of_birth', 'dam', 'sire', 'notes']
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['dam'].queryset = Animal.objects.filter(
            animal_type=AnimalType.COW, gender=Gender.FEMALE, status='ALIVE',
        )
        self.fields['sire'].queryset = Animal.objects.filter(
            animal_type=AnimalType.COW, gender=Gender.MALE, status='ALIVE',
        )
        self.fields['sire'].required = False
        self.fields['dam'].required = False


class MortalityForm(forms.ModelForm):
    """Quick mortality recording form."""

    class Meta:
        model = LifecycleEvent
        fields = ['animal', 'event_date', 'cause_of_death', 'value_loss_tzs', 'notes']
        widgets = {
            'event_date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['animal'].queryset = Animal.objects.filter(status='ALIVE').order_by('animal_type', 'tag_number')
        self.initial['event_type'] = LifecycleEvent.EventType.DEATH

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.event_type = LifecycleEvent.EventType.DEATH
        if commit:
            instance.save()
        return instance


class VaccinationForm(forms.ModelForm):
    class Meta:
        model = VaccinationRecord
        fields = ['animal', 'vaccine_name', 'date_administered', 'dose', 'administered_by', 'next_due_date', 'cost_tzs', 'notes']
        widgets = {
            'date_administered': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'next_due_date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        }


class MedicationForm(forms.ModelForm):
    class Meta:
        model = MedicationRecord
        fields = ['animal', 'medication_name', 'date_administered', 'dosage', 'condition_treated', 'duration_days', 'cost_tzs', 'notes']
        widgets = {
            'date_administered': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        }
