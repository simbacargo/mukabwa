from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from datetime import date, timedelta

from .models import Animal, LifecycleEvent, VaccinationRecord, MedicationRecord


class VaccinationInline(admin.TabularInline):
    model = VaccinationRecord
    extra = 0
    fields = ('vaccine_name', 'date_administered', 'dose', 'administered_by', 'next_due_date', 'cost_tzs')


class MedicationInline(admin.TabularInline):
    model = MedicationRecord
    extra = 0
    fields = ('medication_name', 'date_administered', 'dosage', 'condition_treated', 'duration_days', 'cost_tzs')


class LifecycleEventInline(admin.TabularInline):
    model = LifecycleEvent
    extra = 0
    fields = ('event_type', 'event_date', 'amount_tzs', 'cause_of_death', 'buyer_name', 'notes')


@admin.register(Animal)
class AnimalAdmin(admin.ModelAdmin):
    list_display = (
        'tag_number', 'name', 'animal_type', 'gender', 'status',
        'date_of_birth', 'age_display', 'ear_tag_status', 'location',
    )
    list_filter = ('animal_type', 'status', 'gender', 'is_lactating', 'location')
    search_fields = ('tag_number', 'name', 'breed', 'notes')
    readonly_fields = ('age_display', 'ear_tag_due_date', 'created_at', 'updated_at')
    inlines = [LifecycleEventInline, VaccinationInline, MedicationInline]
    fieldsets = (
        ('Identity', {
            'fields': ('tag_number', 'name', 'animal_type', 'tracking_type', 'gender', 'breed', 'location'),
        }),
        ('Dates & Purchase', {
            'fields': ('date_of_birth', 'date_of_purchase', 'purchase_price', 'age_display', 'ear_tag_due_date'),
        }),
        ('Lineage', {
            'fields': ('sire', 'dam'),
            'classes': ('collapse',),
        }),
        ('Status & Production', {
            'fields': ('status', 'is_lactating', 'weight_kg', 'batch_count', 'current_count'),
        }),
        ('Notes', {
            'fields': ('notes',),
        }),
        ('Audit', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )

    def ear_tag_status(self, obj):
        if obj.animal_type != 'COW' or not obj.date_of_birth:
            return '—'
        due = obj.ear_tag_due_date
        today = date.today()
        if due == today:
            return format_html('<span style="color:red;font-weight:bold;">DUE TODAY</span>')
        if due < today and obj.age_days <= 60:
            return format_html('<span style="color:orange;font-weight:bold;">OVERDUE</span>')
        if due > today and (due - today).days <= 7:
            return format_html('<span style="color:blue;">In {} days</span>', (due - today).days)
        return format_html('<span style="color:grey;">{}</span>', due.strftime('%d/%m/%Y'))

    ear_tag_status.short_description = '21-Day Tag'

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('sire', 'dam', 'created_by')


@admin.register(LifecycleEvent)
class LifecycleEventAdmin(admin.ModelAdmin):
    list_display = ('animal', 'event_type', 'event_date', 'amount_tzs', 'buyer_name', 'cause_of_death')
    list_filter = ('event_type', 'event_date')
    search_fields = ('animal__tag_number', 'animal__name', 'buyer_name', 'cause_of_death')
    date_hierarchy = 'event_date'


@admin.register(VaccinationRecord)
class VaccinationRecordAdmin(admin.ModelAdmin):
    list_display = ('animal', 'vaccine_name', 'date_administered', 'next_due_date', 'cost_tzs')
    list_filter = ('vaccine_name', 'date_administered')
    search_fields = ('animal__tag_number', 'vaccine_name')


@admin.register(MedicationRecord)
class MedicationRecordAdmin(admin.ModelAdmin):
    list_display = ('animal', 'medication_name', 'date_administered', 'condition_treated', 'cost_tzs')
    list_filter = ('medication_name', 'date_administered')
    search_fields = ('animal__tag_number', 'medication_name', 'condition_treated')
