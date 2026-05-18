from django.contrib import admin
from .models import MilkProduction, EggProduction


@admin.register(MilkProduction)
class MilkProductionAdmin(admin.ModelAdmin):
    list_display = ('cow', 'date', 'session', 'liters', 'recorded_by')
    list_filter = ('session', 'date', 'cow__tag_number')
    search_fields = ('cow__tag_number', 'cow__name')
    date_hierarchy = 'date'
    ordering = ['-date', 'session']


@admin.register(EggProduction)
class EggProductionAdmin(admin.ModelAdmin):
    list_display = ('flock', 'date', 'eggs_collected', 'eggs_broken', 'net_eggs', 'recorded_by')
    list_filter = ('date', 'flock__animal_type')
    search_fields = ('flock__tag_number',)
    date_hierarchy = 'date'

    def net_eggs(self, obj):
        return obj.net_eggs
    net_eggs.short_description = 'Net Eggs'
