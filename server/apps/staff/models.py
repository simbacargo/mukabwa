"""
Staff management: employees by department, salary tracking, and remittances.
"""

from datetime import date

from django.contrib.auth.models import User
from django.db import models


class Department(models.TextChoices):
    POULTRY = 'POULTRY', 'Poultry'
    SECURITY = 'SECURITY', 'Security'
    MANAGEMENT = 'MANAGEMENT', 'Management'
    KITCHEN = 'KITCHEN', 'Kitchen'
    MISCELLANEOUS = 'MISC', 'Miscellaneous / General Labour'


class EmploymentType(models.TextChoices):
    PERMANENT = 'PERMANENT', 'Permanent'
    CASUAL = 'CASUAL', 'Casual / Daily'
    CONTRACT = 'CONTRACT', 'Contract'


class StaffMember(models.Model):
    full_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20, blank=True)
    national_id = models.CharField(max_length=30, blank=True)
    department = models.CharField(max_length=15, choices=Department.choices)
    job_title = models.CharField(max_length=100, blank=True)
    employment_type = models.CharField(
        max_length=15,
        choices=EmploymentType.choices,
        default=EmploymentType.PERMANENT,
    )
    # TZS — monthly for permanent, daily rate for casual
    salary_tzs = models.PositiveIntegerField(help_text='Monthly salary or daily rate in TZS')
    date_joined = models.DateField(default=date.today)
    date_left = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    notes = models.TextField(blank=True)
    linked_user = models.OneToOneField(
        User,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='staff_profile',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['department', 'full_name']
        verbose_name = 'Staff Member'
        verbose_name_plural = 'Staff Members'

    def __str__(self):
        return f"{self.full_name} ({self.get_department_display()})"

    @property
    def total_paid_tzs(self):
        return self.salary_payments.aggregate(
            total=models.Sum('amount_tzs')
        )['total'] or 0

    @property
    def months_employed(self):
        end = self.date_left or date.today()
        delta = end - self.date_joined
        return max(delta.days // 30, 0)


class SalaryPayment(models.Model):
    """A single salary disbursement to one staff member."""

    class PaymentMethod(models.TextChoices):
        CASH = 'CASH', 'Cash'
        MOBILE = 'MOBILE', 'Mobile Money (M-Pesa / Tigo Pesa)'
        BANK = 'BANK', 'Bank Transfer'

    staff = models.ForeignKey(StaffMember, on_delete=models.CASCADE, related_name='salary_payments')
    period_month = models.PositiveSmallIntegerField(help_text='Month number (1-12)')
    period_year = models.PositiveSmallIntegerField(help_text='e.g. 2024')
    amount_tzs = models.PositiveIntegerField(help_text='Amount paid in TZS')
    payment_date = models.DateField(default=date.today)
    payment_method = models.CharField(
        max_length=10, choices=PaymentMethod.choices, default=PaymentMethod.CASH,
    )
    reference = models.CharField(max_length=100, blank=True, help_text='Receipt or transaction ref')
    notes = models.CharField(max_length=255, blank=True)
    recorded_by = models.ForeignKey(
        User,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='salary_payments_recorded',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['staff', 'period_month', 'period_year']
        ordering = ['-period_year', '-period_month']
        verbose_name = 'Salary Payment'
        verbose_name_plural = 'Salary Payments'

    def __str__(self):
        return (
            f"{self.staff.full_name} – {self.period_month:02d}/{self.period_year} "
            f"– TZS {self.amount_tzs:,}"
        )


class Remittance(models.Model):
    """
    Any money transfer: staff advances, supplier payments, external transfers,
    loan repayments, etc.
    """

    class RemittanceType(models.TextChoices):
        STAFF_ADVANCE = 'ADVANCE', 'Staff Advance'
        SUPPLIER = 'SUPPLIER', 'Supplier Payment'
        LOAN_REPAYMENT = 'LOAN', 'Loan Repayment'
        EXTERNAL = 'EXTERNAL', 'External Transfer'
        OTHER = 'OTHER', 'Other'

    class PaymentMethod(models.TextChoices):
        CASH = 'CASH', 'Cash'
        MOBILE = 'MOBILE', 'Mobile Money'
        BANK = 'BANK', 'Bank Transfer'

    remittance_type = models.CharField(max_length=10, choices=RemittanceType.choices)
    recipient_name = models.CharField(max_length=150)
    staff = models.ForeignKey(
        StaffMember,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='remittances',
        help_text='Link to staff member if applicable',
    )
    amount_tzs = models.PositiveIntegerField(help_text='Amount in TZS')
    remittance_date = models.DateField(default=date.today)
    payment_method = models.CharField(
        max_length=10, choices=PaymentMethod.choices, default=PaymentMethod.CASH,
    )
    purpose = models.CharField(max_length=255)
    reference = models.CharField(max_length=100, blank=True)
    recorded_by = models.ForeignKey(
        User,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='remittances_recorded',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-remittance_date']
        verbose_name = 'Remittance'
        verbose_name_plural = 'Remittances'

    def __str__(self):
        return (
            f"{self.get_remittance_type_display()} – {self.recipient_name} "
            f"– TZS {self.amount_tzs:,} on {self.remittance_date:%d/%m/%Y}"
        )
