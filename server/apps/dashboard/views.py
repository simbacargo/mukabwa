from datetime import date, timedelta

from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Sum, Count, Q
from django.shortcuts import redirect, render
from django.views.generic import TemplateView

from apps.livestock.models import Animal, AnimalType, AnimalStatus, LifecycleEvent
from apps.production.models import MilkProduction, EggProduction
from apps.sales.models import Sale
from apps.expenses.models import Expense
from apps.feed.models import FeedStock
from apps.veterinary.models import VetVisit


def _livestock_counts():
    return {
        atype: Animal.objects.filter(animal_type=atype, status=AnimalStatus.ALIVE).count()
        for atype, _ in AnimalType.choices
    }


def _today_milk():
    return MilkProduction.objects.filter(date=date.today()).aggregate(t=Sum('liters'))['t'] or 0


def _today_eggs():
    return EggProduction.objects.filter(date=date.today()).aggregate(t=Sum('eggs_collected'))['t'] or 0


def _month_revenue():
    today = date.today()
    return (
        Sale.objects
        .filter(sale_date__year=today.year, sale_date__month=today.month)
        .aggregate(t=Sum('total_amount_tzs'))['t'] or 0
    )


def _month_expenses():
    today = date.today()
    return (
        Expense.objects
        .filter(expense_date__year=today.year, expense_date__month=today.month)
        .aggregate(t=Sum('amount_tzs'))['t'] or 0
    )


def _today_revenue():
    return (
        Sale.objects
        .filter(sale_date=date.today())
        .aggregate(t=Sum('total_amount_tzs'))['t'] or 0
    )


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'dashboard/index.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        today = date.today()

        # Livestock
        livestock_counts = _livestock_counts()
        ctx['livestock_counts'] = livestock_counts
        ctx['total_alive'] = sum(livestock_counts.values())

        # Production
        ctx['today_milk'] = _today_milk()
        ctx['today_eggs'] = _today_eggs()
        ctx['lactating_cows'] = Animal.objects.lactating().count()

        # Financials
        ctx['today_revenue'] = _today_revenue()
        ctx['month_revenue'] = _month_revenue()
        ctx['month_expenses'] = _month_expenses()
        ctx['month_profit'] = ctx['month_revenue'] - ctx['month_expenses']

        # Mortalities
        ctx['deaths_today'] = LifecycleEvent.objects.filter(
            event_type=LifecycleEvent.EventType.DEATH,
            event_date=today,
        ).count()
        ctx['deaths_this_month'] = LifecycleEvent.objects.filter(
            event_type=LifecycleEvent.EventType.DEATH,
            event_date__year=today.year,
            event_date__month=today.month,
        ).count()

        # Recent mortality list
        ctx['recent_deaths'] = (
            LifecycleEvent.objects
            .filter(event_type=LifecycleEvent.EventType.DEATH)
            .select_related('animal')
            .order_by('-event_date')[:5]
        )

        # 21-day ear-tag alerts
        ctx['ear_tag_due_today'] = Animal.objects.ear_tag_due_today()
        ctx['ear_tag_overdue'] = Animal.objects.ear_tag_overdue()
        ctx['ear_tag_upcoming'] = Animal.objects.ear_tag_upcoming(days_ahead=7)

        # Feed alerts
        from django.db.models import F
        ctx['low_feed_stocks'] = FeedStock.objects.filter(
            quantity_on_hand__lte=F('reorder_level')
        )

        # Upcoming vet follow-ups
        ctx['vet_followups_due'] = VetVisit.objects.filter(
            follow_up_required=True,
            follow_up_date__lte=today + timedelta(days=7),
            follow_up_date__gte=today,
        ).order_by('follow_up_date')[:5]

        # Recent sales
        ctx['recent_sales'] = Sale.objects.prefetch_related('items').order_by('-sale_date')[:5]

        # Milk trend (last 7 days)
        ctx['milk_trend'] = [
            {
                'date': today - timedelta(days=i),
                'total': MilkProduction.objects.filter(
                    date=today - timedelta(days=i)
                ).aggregate(t=Sum('liters'))['t'] or 0,
            }
            for i in range(6, -1, -1)
        ]

        # Quick-log helpers used by dashboard inline forms
        ctx['today'] = today
        ctx['lactating_cows_list'] = Animal.objects.lactating()
        ctx['poultry_flocks'] = Animal.objects.filter(
            animal_type__in=[AnimalType.CHICKEN, AnimalType.DUCK],
            status=AnimalStatus.ALIVE,
        )
        ctx['today_milk_records'] = (
            MilkProduction.objects.filter(date=today)
            .select_related('cow', 'recorded_by')
            .order_by('cow__tag_number', 'session')
        )
        ctx['today_egg_records'] = (
            EggProduction.objects.filter(date=today)
            .select_related('flock')
            .order_by('-eggs_collected')
        )
        ctx['livestock_type_choices'] = AnimalType.choices
        # Per-type counts as a dict for the template
        ctx['livestock_counts'] = livestock_counts

        return ctx


# ---------------------------------------------------------------------------
# HTMX refresh endpoints — polled or triggered by client events
# ---------------------------------------------------------------------------

@login_required
def htmx_dashboard_stats(request):
    """Refreshes the top KPI cards."""
    today = date.today()
    from django.db.models import F
    context = {
        'today_milk': _today_milk(),
        'today_eggs': _today_eggs(),
        'today_revenue': _today_revenue(),
        'total_alive': Animal.objects.filter(status=AnimalStatus.ALIVE).count(),
        'deaths_today': LifecycleEvent.objects.filter(
            event_type=LifecycleEvent.EventType.DEATH,
            event_date=today,
        ).count(),
        'low_feed_count': FeedStock.objects.filter(
            quantity_on_hand__lte=F('reorder_level')
        ).count(),
    }
    return render(request, 'dashboard/partials/kpi_cards.html', context)


@login_required
def htmx_ear_tag_summary(request):
    """Refreshes the ear-tag alert banner on the dashboard."""
    context = {
        'ear_tag_due_today': Animal.objects.ear_tag_due_today(),
        'ear_tag_overdue': Animal.objects.ear_tag_overdue(),
        'ear_tag_upcoming': Animal.objects.ear_tag_upcoming(days_ahead=7),
    }
    return render(request, 'dashboard/partials/ear_tag_summary.html', context)
