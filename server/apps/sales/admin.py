from django.contrib import admin
from .models import Sale, SaleItem


class SaleItemInline(admin.TabularInline):
    model = SaleItem
    extra = 1
    fields = ('product_type', 'description', 'quantity', 'unit', 'unit_price_tzs', 'line_total_tzs', 'animal')
    readonly_fields = ('line_total_tzs',)


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ('id', 'sale_date', 'buyer_name', 'total_amount_tzs', 'amount_received_tzs', 'balance_due', 'payment_method')
    list_filter = ('sale_date', 'payment_method')
    search_fields = ('buyer_name', 'buyer_phone', 'notes')
    date_hierarchy = 'sale_date'
    readonly_fields = ('total_amount_tzs',)
    inlines = [SaleItemInline]

    def balance_due(self, obj):
        return f"TZS {obj.balance_due_tzs:,}"
    balance_due.short_description = 'Balance Due'


@admin.register(SaleItem)
class SaleItemAdmin(admin.ModelAdmin):
    list_display = ('sale', 'product_type', 'quantity', 'unit', 'unit_price_tzs', 'line_total_tzs')
    list_filter = ('product_type',)
    readonly_fields = ('line_total_tzs',)
