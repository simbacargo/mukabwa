from django import forms
from .models import MilkProduction, EggProduction
from apps.livestock.models import Animal, AnimalType, AnimalStatus, Gender


class MilkProductionForm(forms.ModelForm):
    class Meta:
        model = MilkProduction
        fields = ['cow', 'date', 'session', 'liters', 'notes']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'liters': forms.NumberInput(attrs={'step': '0.1', 'min': '0.1', 'placeholder': '0.0'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['cow'].queryset = Animal.objects.filter(
            animal_type=AnimalType.COW,
            gender=Gender.FEMALE,
            status=AnimalStatus.ALIVE,
        ).order_by('tag_number')
        self.fields['cow'].label_from_instance = lambda obj: (
            f"{obj.tag_number} – {obj.name or 'Unnamed'}"
        )


class EggProductionForm(forms.ModelForm):
    class Meta:
        model = EggProduction
        fields = ['flock', 'date', 'eggs_collected', 'eggs_broken', 'notes']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['flock'].queryset = Animal.objects.filter(
            animal_type__in=[AnimalType.CHICKEN, AnimalType.DUCK],
            status=AnimalStatus.ALIVE,
        ).order_by('animal_type', 'tag_number')
        self.fields['flock'].label_from_instance = lambda obj: (
            f"{obj.get_animal_type_display()} – {obj.tag_number} ({obj.current_count} birds)"
        )
