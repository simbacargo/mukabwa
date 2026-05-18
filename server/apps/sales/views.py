from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import DetailView, ListView
from django import forms

from .models import Sale, SaleItem, ProductType, PaymentMethod


class SaleForm(forms.ModelForm):
    class Meta:
        model = Sale
        fields = ['sale_date', 'buyer_name', 'buyer_phone', 'payment_method', 'amount_received_tzs', 'notes']
        widgets = {'sale_date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')}


class SaleItemForm(forms.ModelForm):
    class Meta:
        model = SaleItem
        fields = ['product_type', 'description', 'quantity', 'unit', 'unit_price_tzs', 'animal']
        widgets = {'quantity': forms.NumberInput(attrs={'step': '0.01'})}


class SaleListView(LoginRequiredMixin, ListView):
    model = Sale
    template_name = 'sales/sale_list.html'
    context_object_name = 'sales'
    paginate_by = 30

    def get_queryset(self):
        qs = Sale.objects.prefetch_related('items').order_by('-sale_date')
        start = self.request.GET.get('start')
        end = self.request.GET.get('end')
        if start:
            qs = qs.filter(sale_date__gte=start)
        if end:
            qs = qs.filter(sale_date__lte=end)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        qs = self.get_queryset()
        ctx['total_revenue'] = qs.aggregate(t=Sum('total_amount_tzs'))['t'] or 0
        ctx['today_revenue'] = (
            Sale.objects.filter(sale_date=date.today())
            .aggregate(t=Sum('total_amount_tzs'))['t'] or 0
        )
        return ctx


class SaleDetailView(LoginRequiredMixin, DetailView):
    model = Sale
    template_name = 'sales/sale_detail.html'
    context_object_name = 'sale'

    def get_queryset(self):
        return Sale.objects.prefetch_related('items__animal')


@login_required
def sale_create(request):
    if request.method == 'POST':
        form = SaleForm(request.POST)
        if form.is_valid():
            sale = form.save(commit=False)
            sale.recorded_by = request.user
            sale.save()
            messages.success(request, f'Sale #{sale.pk} created. Add line items below.')
            return redirect('sales:sale_detail', pk=sale.pk)
    else:
        form = SaleForm(initial={'sale_date': date.today()})
    return render(request, 'sales/sale_form.html', {'form': form})


@login_required
def htmx_add_sale_item(request, sale_pk):
    sale = get_object_or_404(Sale, pk=sale_pk)
    if request.method == 'POST':
        form = SaleItemForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.sale = sale
            item.save()
            sale.refresh_from_db()
            response = render(request, 'sales/partials/sale_item_row.html', {
                'item': item, 'sale': sale,
            })
            response['HX-Trigger'] = 'saleItemAdded'
            return response
        return render(request, 'sales/partials/sale_item_form.html', {'form': form, 'sale': sale}, status=422)
    form = SaleItemForm()
    return render(request, 'sales/partials/sale_item_form.html', {'form': form, 'sale': sale})


@login_required
def htmx_sale_total(request, sale_pk):
    sale = get_object_or_404(Sale, pk=sale_pk)
    sale.refresh_from_db()
    return render(request, 'sales/partials/sale_total.html', {'sale': sale})
