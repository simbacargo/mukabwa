from django.contrib import admin
from .models import VegetableCrop, CropActivity, CropInputPurchase


class CropActivityInline(admin.TabularInline):
    model = CropActivity
    extra = 0
    fields = ('activity_type', 'activity_date', 'chemical_name', 'fertilizer_name', 'cost_tzs', 'performed_by')


class CropInputInline(admin.TabularInline):
    model = CropInputPurchase
    extra = 0
    fields = ('input_category', 'item_name', 'quantity', 'unit', 'unit_cost_tzs', 'total_cost_tzs', 'purchase_date')
    readonly_fields = ('total_cost_tzs',)


@admin.register(VegetableCrop)
class VegetableCropAdmin(admin.ModelAdmin):
    list_display = ('name', 'variety', 'field_section', 'status', 'planting_date', 'expected_harvest_date', 'yield_kg')
    list_filter = ('status', 'name')
    search_fields = ('name', 'variety', 'field_section')
    inlines = [CropActivityInline, CropInputInline]


@admin.register(CropActivity)
class CropActivityAdmin(admin.ModelAdmin):
    list_display = ('crop', 'activity_type', 'activity_date', 'chemical_name', 'cost_tzs', 'performed_by')
    list_filter = ('activity_type', 'activity_date')
    date_hierarchy = 'activity_date'


@admin.register(CropInputPurchase)
class CropInputPurchaseAdmin(admin.ModelAdmin):
    list_display = ('item_name', 'input_category', 'crop', 'quantity', 'unit', 'total_cost_tzs', 'purchase_date')
    list_filter = ('input_category', 'purchase_date')
    readonly_fields = ('total_cost_tzs',)
