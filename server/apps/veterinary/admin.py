from django.contrib import admin
from .models import VetVisit, VetVisitAnimal


class VetVisitAnimalInline(admin.TabularInline):
    model = VetVisitAnimal
    extra = 1
    fields = ('animal', 'condition', 'treatment_given', 'medication_used', 'dosage', 'cost_tzs', 'outcome')


@admin.register(VetVisit)
class VetVisitAdmin(admin.ModelAdmin):
    list_display = (
        'doctor_name', 'visit_date', 'reason', 'total_cost_tzs',
        'follow_up_required', 'follow_up_date', 'animals_count',
    )
    list_filter = ('visit_date', 'follow_up_required')
    search_fields = ('doctor_name', 'reason', 'diagnosis')
    date_hierarchy = 'visit_date'
    inlines = [VetVisitAnimalInline]

    def animals_count(self, obj):
        return obj.animals_treated.count()
    animals_count.short_description = 'Animals Treated'
