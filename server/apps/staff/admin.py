from django.contrib import admin
from .models import StaffMember, SalaryPayment, Remittance


class SalaryPaymentInline(admin.TabularInline):
    model = SalaryPayment
    extra = 0
    fields = ('period_month', 'period_year', 'amount_tzs', 'payment_date', 'payment_method', 'reference')


@admin.register(StaffMember)
class StaffMemberAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'department', 'job_title', 'employment_type', 'salary_tzs', 'is_active', 'date_joined')
    list_filter = ('department', 'employment_type', 'is_active')
    search_fields = ('full_name', 'phone', 'national_id')
    inlines = [SalaryPaymentInline]


@admin.register(SalaryPayment)
class SalaryPaymentAdmin(admin.ModelAdmin):
    list_display = ('staff', 'period_month', 'period_year', 'amount_tzs', 'payment_date', 'payment_method')
    list_filter = ('period_year', 'payment_method')
    search_fields = ('staff__full_name',)


@admin.register(Remittance)
class RemittanceAdmin(admin.ModelAdmin):
    list_display = ('remittance_type', 'recipient_name', 'amount_tzs', 'remittance_date', 'payment_method', 'purpose')
    list_filter = ('remittance_type', 'payment_method', 'remittance_date')
    search_fields = ('recipient_name', 'purpose', 'reference')
    date_hierarchy = 'remittance_date'
