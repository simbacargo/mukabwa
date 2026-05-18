from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import DetailView, ListView
from django import forms

from .models import StaffMember, SalaryPayment, Remittance, Department


class StaffListView(LoginRequiredMixin, ListView):
    model = StaffMember
    template_name = 'staff/staff_list.html'
    context_object_name = 'staff_members'

    def get_queryset(self):
        qs = StaffMember.objects.filter(is_active=True).order_by('department', 'full_name')
        dept = self.request.GET.get('department')
        if dept:
            qs = qs.filter(department=dept)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['departments'] = Department.choices
        ctx['current_department'] = self.request.GET.get('department', '')
        return ctx


class StaffDetailView(LoginRequiredMixin, DetailView):
    model = StaffMember
    template_name = 'staff/staff_detail.html'
    context_object_name = 'member'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['salary_payments'] = self.object.salary_payments.all()[:24]
        ctx['remittances'] = self.object.remittances.all()[:12]
        return ctx


class StaffForm(forms.ModelForm):
    class Meta:
        model = StaffMember
        fields = ['full_name', 'phone', 'national_id', 'department', 'job_title',
                  'employment_type', 'salary_tzs', 'date_joined', 'notes']
        widgets = {'date_joined': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')}


class SalaryPaymentForm(forms.ModelForm):
    class Meta:
        model = SalaryPayment
        fields = ['staff', 'period_month', 'period_year', 'amount_tzs', 'payment_date', 'payment_method', 'reference', 'notes']
        widgets = {'payment_date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')}


class RemittanceForm(forms.ModelForm):
    class Meta:
        model = Remittance
        fields = ['remittance_type', 'recipient_name', 'staff', 'amount_tzs',
                  'remittance_date', 'payment_method', 'purpose', 'reference']
        widgets = {'remittance_date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')}


@login_required
def staff_create(request):
    form = StaffForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Staff member added.')
        return redirect('staff:staff_list')
    return render(request, 'staff/staff_form.html', {'form': form, 'title': 'Add Staff Member'})


@login_required
def staff_edit(request, pk):
    member = get_object_or_404(StaffMember, pk=pk)
    form = StaffForm(request.POST or None, instance=member)
    if form.is_valid():
        form.save()
        messages.success(request, 'Staff member updated.')
        return redirect('staff:staff_detail', pk=member.pk)
    return render(request, 'staff/staff_form.html', {'form': form, 'title': 'Edit Staff Member', 'member': member})


@login_required
def salary_payment_create(request):
    form = SalaryPaymentForm(request.POST or None)
    if form.is_valid():
        payment = form.save(commit=False)
        payment.recorded_by = request.user
        payment.save()
        messages.success(request, 'Salary payment recorded.')
        return redirect('staff:staff_detail', pk=payment.staff.pk)
    return render(request, 'staff/salary_form.html', {'form': form})


@login_required
def remittance_create(request):
    form = RemittanceForm(request.POST or None)
    if form.is_valid():
        rem = form.save(commit=False)
        rem.recorded_by = request.user
        rem.save()
        messages.success(request, 'Remittance recorded.')
        return redirect('staff:remittance_list')
    return render(request, 'staff/remittance_form.html', {'form': form})


class RemittanceListView(LoginRequiredMixin, ListView):
    model = Remittance
    template_name = 'staff/remittance_list.html'
    context_object_name = 'remittances'
    paginate_by = 30
    ordering = ['-remittance_date']
