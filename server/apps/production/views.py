from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import ListView

from .forms import EggProductionForm, MilkProductionForm
from .models import EggProduction, MilkProduction
from apps.livestock.models import Animal, AnimalType, AnimalStatus, Gender


class MilkLogView(LoginRequiredMixin, ListView):
    """
    Shows today's milk records and the quick-log form.
    The form submits via HTMX; this view only renders the full page.
    """

    model = MilkProduction
    template_name = 'production/milk_log.html'
    context_object_name = 'records'
    paginate_by = 50

    def get_queryset(self):
        log_date = self.request.GET.get('date', str(date.today()))
        try:
            from datetime import datetime
            log_date = datetime.strptime(log_date, '%Y-%m-%d').date()
        except ValueError:
            log_date = date.today()
        self.log_date = log_date
        return (
            MilkProduction.objects
            .filter(date=log_date)
            .select_related('cow', 'recorded_by')
            .order_by('cow__tag_number', 'session')
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['form'] = MilkProductionForm(initial={'date': self.log_date})
        ctx['log_date'] = self.log_date
        ctx['daily_total'] = self.get_queryset().aggregate(t=Sum('liters'))['t'] or 0
        ctx['lactating_cows'] = Animal.objects.lactating().count()
        return ctx


class EggLogView(LoginRequiredMixin, ListView):
    model = EggProduction
    template_name = 'production/egg_log.html'
    context_object_name = 'records'
    paginate_by = 50

    def get_queryset(self):
        log_date = self.request.GET.get('date', str(date.today()))
        try:
            from datetime import datetime
            log_date = datetime.strptime(log_date, '%Y-%m-%d').date()
        except ValueError:
            log_date = date.today()
        self.log_date = log_date
        return (
            EggProduction.objects
            .filter(date=log_date)
            .select_related('flock', 'recorded_by')
            .order_by('-eggs_collected')
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['form'] = EggProductionForm(initial={'date': self.log_date})
        ctx['log_date'] = self.log_date
        ctx['daily_total'] = self.get_queryset().aggregate(t=Sum('eggs_collected'))['t'] or 0
        ctx['daily_broken'] = self.get_queryset().aggregate(t=Sum('eggs_broken'))['t'] or 0
        return ctx


# ---------------------------------------------------------------------------
# HTMX endpoints
# ---------------------------------------------------------------------------

@login_required
def htmx_log_milk(request):
    """
    POST: validate + save a milk record, return the new table row partial.
    GET: return the empty form partial (used when the form must be reset).
    """
    if request.method == 'POST':
        form = MilkProductionForm(request.POST)
        if form.is_valid():
            record = form.save(commit=False)
            record.recorded_by = request.user
            record.save()
            # Recalculate daily total for the trigger
            log_date = record.date
            daily_total = (
                MilkProduction.objects
                .filter(date=log_date)
                .aggregate(t=Sum('liters'))['t'] or 0
            )
            response = render(
                request,
                'production/partials/milk_row.html',
                {
                    'record': record,
                    'daily_total': daily_total,
                    'log_date': log_date,
                    'success': True,
                },
            )
            response['HX-Trigger'] = 'milkRecordAdded'
            return response
        # Return the form with errors; HTMX swaps into the form container
        return render(request, 'production/partials/milk_form.html', {'form': form}, status=422)

    form = MilkProductionForm(initial={'date': date.today()})
    return render(request, 'production/partials/milk_form.html', {'form': form})


@login_required
def htmx_delete_milk(request, pk):
    """Delete a milk record and return an empty response (row removed by OOB)."""
    record = get_object_or_404(MilkProduction, pk=pk)
    log_date = record.date
    record.delete()
    daily_total = (
        MilkProduction.objects.filter(date=log_date).aggregate(t=Sum('liters'))['t'] or 0
    )
    response = HttpResponse('')
    response['HX-Trigger'] = 'milkRecordAdded'
    return response


@login_required
def htmx_log_egg(request):
    if request.method == 'POST':
        form = EggProductionForm(request.POST)
        if form.is_valid():
            record = form.save(commit=False)
            record.recorded_by = request.user
            record.save()
            log_date = record.date
            daily_total = (
                EggProduction.objects
                .filter(date=log_date)
                .aggregate(t=Sum('eggs_collected'))['t'] or 0
            )
            response = render(
                request,
                'production/partials/egg_row.html',
                {'record': record, 'daily_total': daily_total, 'success': True},
            )
            response['HX-Trigger'] = 'eggRecordAdded'
            return response
        return render(request, 'production/partials/egg_form.html', {'form': form}, status=422)

    form = EggProductionForm(initial={'date': date.today()})
    return render(request, 'production/partials/egg_form.html', {'form': form})


@login_required
def htmx_milk_daily_total(request):
    """Refreshes just the daily total banner — triggered by milkRecordAdded."""
    log_date_str = request.GET.get('date', str(date.today()))
    try:
        from datetime import datetime
        log_date = datetime.strptime(log_date_str, '%Y-%m-%d').date()
    except ValueError:
        log_date = date.today()
    daily_total = MilkProduction.objects.filter(date=log_date).aggregate(t=Sum('liters'))['t'] or 0
    return render(request, 'production/partials/milk_daily_total.html', {
        'daily_total': daily_total,
        'log_date': log_date,
    })


# Needed by delete view
from django.http import HttpResponse
