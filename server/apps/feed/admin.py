from django.contrib import admin
from django.utils.html import format_html
from .models import FeedStock, FeedPurchase, FeedConsumptionLog


@admin.register(FeedStock)
class FeedStockAdmin(admin.ModelAdmin):
    list_display = ('category', 'feed_name', 'quantity_on_hand', 'unit', 'reorder_level', 'stock_status')
    readonly_fields = ('updated_at',)

    def stock_status(self, obj):
        if obj.is_low:
            return format_html('<span style="color:red;font-weight:bold;">⚠ Low Stock</span>')
        return format_html('<span style="color:green;">OK</span>')
    stock_status.short_description = 'Status'


@admin.register(FeedPurchase)
class FeedPurchaseAdmin(admin.ModelAdmin):
    list_display = ('category', 'feed_name', 'quantity', 'unit', 'cost_per_unit_tzs', 'total_cost_tzs', 'purchase_date', 'supplier')
    list_filter = ('category', 'purchase_date')
    date_hierarchy = 'purchase_date'
    readonly_fields = ('total_cost_tzs',)


@admin.register(FeedConsumptionLog)
class FeedConsumptionLogAdmin(admin.ModelAdmin):
    list_display = ('category', 'date', 'quantity_used', 'unit', 'animal_group_note', 'recorded_by')
    list_filter = ('category', 'date')
    date_hierarchy = 'date'
