from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Sum
from django.shortcuts import redirect, render
from django.views.generic import ListView
from django import forms

from .models import Expense, GeneralPurchase, ExpenseCategory


class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ['category', 'description', 'amount_tzs', 'expense_date',
                  'payment_method', 'supplier_or_payee', 'receipt_reference', 'notes']
        widgets = {'expense_date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')}


class PurchaseForm(forms.ModelForm):
    class Meta:
        model = GeneralPurchase
        fields = ['category', 'item_name', 'quantity', 'unit', 'unit_cost_tzs',
                  'supplier', 'purchase_date', 'payment_method', 'notes']
        widgets = {'purchase_date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')}


class ExpenseListView(LoginRequiredMixin, ListView):
    model = Expense
    template_name = 'expenses/expense_list.html'
    context_object_name = 'expenses'
    paginate_by = 30

    def get_queryset(self):
        qs = Expense.objects.order_by('-expense_date')
        cat = self.request.GET.get('category')
        if cat:
            qs = qs.filter(category=cat)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['categories'] = ExpenseCategory.choices
        ctx['current_category'] = self.request.GET.get('category', '')
        ctx['month_total'] = (
            Expense.objects.filter(expense_date__month=date.today().month,
                                   expense_date__year=date.today().year)
            .aggregate(t=Sum('amount_tzs'))['t'] or 0
        )
        ctx['form'] = ExpenseForm(initial={'expense_date': date.today()})
        return ctx


@login_required
def expense_create(request):
    if request.method == 'POST':
        form = ExpenseForm(request.POST)
        if form.is_valid():
            exp = form.save(commit=False)
            exp.recorded_by = request.user
            exp.save()
            if request.htmx:
                return render(request, 'expenses/partials/expense_row.html', {'expense': exp})
            messages.success(request, 'Expense recorded.')
            return redirect('expenses:expense_list')
        if request.htmx:
            return render(request, 'expenses/partials/expense_form.html', {'form': form}, status=422)
    else:
        form = ExpenseForm(initial={'expense_date': date.today()})
    return render(request, 'expenses/expense_form.html', {'form': form})


class PurchaseListView(LoginRequiredMixin, ListView):
    model = GeneralPurchase
    template_name = 'expenses/purchase_list.html'
    context_object_name = 'purchases'
    paginate_by = 30
    ordering = ['-purchase_date']


@login_required
def purchase_create(request):
    form = PurchaseForm(request.POST or None)
    if form.is_valid():
        purchase = form.save(commit=False)
        purchase.recorded_by = request.user
        purchase.save()
        messages.success(request, 'Purchase recorded.')
        return redirect('expenses:purchase_list')
    return render(request, 'expenses/purchase_form.html', {'form': form})
