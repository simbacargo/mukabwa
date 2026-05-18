from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect, render
from django.views.generic import ListView

from .models import FeedStock, FeedPurchase, FeedConsumptionLog
from django import forms


class FeedStockListView(LoginRequiredMixin, ListView):
    model = FeedStock
    template_name = 'feed/stock_list.html'
    context_object_name = 'stocks'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['form'] = FeedConsumptionForm()
        return ctx


class FeedPurchaseForm(forms.ModelForm):
    class Meta:
        model = FeedPurchase
        fields = ['category', 'feed_name', 'quantity', 'unit', 'cost_per_unit_tzs', 'supplier', 'purchase_date', 'notes']
        widgets = {'purchase_date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')}


class FeedConsumptionForm(forms.ModelForm):
    class Meta:
        model = FeedConsumptionLog
        fields = ['category', 'date', 'quantity_used', 'unit', 'animal_group_note', 'notes']
        widgets = {'date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')}


@login_required
def feed_purchase_create(request):
    if request.method == 'POST':
        form = FeedPurchaseForm(request.POST)
        if form.is_valid():
            purchase = form.save(commit=False)
            purchase.recorded_by = request.user
            purchase.save()
            if request.htmx:
                stocks = FeedStock.objects.all()
                return render(request, 'feed/partials/stock_table.html', {'stocks': stocks})
            messages.success(request, 'Feed purchase recorded and stock updated.')
            return redirect('feed:stock_list')
    else:
        form = FeedPurchaseForm()
    return render(request, 'feed/purchase_form.html', {'form': form})


@login_required
def feed_consumption_create(request):
    if request.method == 'POST':
        form = FeedConsumptionForm(request.POST)
        if form.is_valid():
            log = form.save(commit=False)
            log.recorded_by = request.user
            log.save()
            if request.htmx:
                stocks = FeedStock.objects.all()
                return render(request, 'feed/partials/stock_table.html', {'stocks': stocks})
            messages.success(request, 'Feed consumption logged and stock deducted.')
            return redirect('feed:stock_list')
        if request.htmx:
            return render(request, 'feed/partials/consumption_form.html', {'form': form}, status=422)
    else:
        form = FeedConsumptionForm()
    return render(request, 'feed/consumption_form.html', {'form': form})


class FeedPurchaseListView(LoginRequiredMixin, ListView):
    model = FeedPurchase
    template_name = 'feed/purchase_list.html'
    context_object_name = 'purchases'
    paginate_by = 30


class FeedConsumptionListView(LoginRequiredMixin, ListView):
    model = FeedConsumptionLog
    template_name = 'feed/consumption_list.html'
    context_object_name = 'logs'
    paginate_by = 30
