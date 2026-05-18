from django.contrib import admin
from .models import Expense, GeneralPurchase


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ('category', 'description', 'amount_tzs', 'expense_date', 'payment_method', 'supplier_or_payee')
    list_filter = ('category', 'expense_date', 'payment_method')
    search_fields = ('description', 'supplier_or_payee', 'receipt_reference')
    date_hierarchy = 'expense_date'


@admin.register(GeneralPurchase)
class GeneralPurchaseAdmin(admin.ModelAdmin):
    list_display = ('item_name', 'category', 'quantity', 'unit', 'unit_cost_tzs', 'total_cost_tzs', 'purchase_date', 'supplier')
    list_filter = ('category', 'purchase_date')
    search_fields = ('item_name', 'supplier')
    date_hierarchy = 'purchase_date'
    readonly_fields = ('total_cost_tzs',)
