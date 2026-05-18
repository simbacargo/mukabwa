from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import DetailView, ListView

from .forms import AnimalForm, MortalityForm, QuickBirthForm, VaccinationForm, MedicationForm
from .models import Animal, AnimalStatus, AnimalType, LifecycleEvent, VaccinationRecord, MedicationRecord


class AnimalListView(LoginRequiredMixin, ListView):
    model = Animal
    template_name = 'livestock/animal_list.html'
    context_object_name = 'animals'
    paginate_by = 25

    def get_queryset(self):
        qs = Animal.objects.select_related('sire', 'dam').order_by('animal_type', 'tag_number')
        animal_type = self.request.GET.get('type')
        status = self.request.GET.get('status', 'ALIVE')
        q = self.request.GET.get('q', '').strip()

        if animal_type:
            qs = qs.filter(animal_type=animal_type)
        if status:
            qs = qs.filter(status=status)
        if q:
            qs = qs.filter(
                Q(tag_number__icontains=q) | Q(name__icontains=q) | Q(breed__icontains=q)
            )
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['animal_types'] = AnimalType.choices
        ctx['status_choices'] = AnimalStatus.choices
        ctx['current_type'] = self.request.GET.get('type', '')
        ctx['current_status'] = self.request.GET.get('status', 'ALIVE')
        ctx['search_query'] = self.request.GET.get('q', '')
        ctx['ear_tag_alerts'] = Animal.objects.ear_tag_due_today()
        ctx['ear_tag_overdue'] = Animal.objects.ear_tag_overdue()
        return ctx


class AnimalDetailView(LoginRequiredMixin, DetailView):
    model = Animal
    template_name = 'livestock/animal_detail.html'
    context_object_name = 'animal'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        animal = self.object
        ctx['lifecycle_events'] = animal.lifecycle_events.all()[:20]
        ctx['vaccinations'] = animal.vaccinations.all()[:10]
        ctx['medications'] = animal.medications.all()[:10]
        if animal.animal_type == AnimalType.COW and animal.gender == 'F':
            from apps.production.models import MilkProduction
            ctx['milk_records'] = animal.milk_productions.all()[:30]
            ctx['total_milk_30d'] = animal.milk_productions.filter(
                date__gte=date.today().replace(day=1)
            ).aggregate(t=__import__('django.db.models', fromlist=['Sum']).Sum('liters'))['t'] or 0
        return ctx


@login_required
def animal_create(request):
    if request.method == 'POST':
        form = AnimalForm(request.POST, request.FILES)
        if form.is_valid():
            animal = form.save(commit=False)
            animal.created_by = request.user
            animal.save()
            messages.success(request, f'Animal {animal.tag_number} added successfully.')
            return redirect('livestock:animal_detail', pk=animal.pk)
    else:
        form = AnimalForm()
    return render(request, 'livestock/animal_form.html', {'form': form, 'title': 'Add Animal'})


@login_required
def animal_edit(request, pk):
    animal = get_object_or_404(Animal, pk=pk)
    if request.method == 'POST':
        form = AnimalForm(request.POST, request.FILES, instance=animal)
        if form.is_valid():
            form.save()
            messages.success(request, f'Animal {animal.tag_number} updated.')
            return redirect('livestock:animal_detail', pk=animal.pk)
    else:
        form = AnimalForm(instance=animal)
    return render(request, 'livestock/animal_form.html', {'form': form, 'title': 'Edit Animal', 'animal': animal})


# ---------------------------------------------------------------------------
# HTMX endpoints
# ---------------------------------------------------------------------------

@login_required
def htmx_quick_birth(request):
    """
    HTMX endpoint: renders a quick-birth form inline.
    POST saves and returns an updated partial; GET returns the empty form.
    """
    if request.method == 'POST':
        form = QuickBirthForm(request.POST)
        if form.is_valid():
            animal = form.save(commit=False)
            animal.created_by = request.user
            animal.save()
            # Record a BIRTH lifecycle event
            LifecycleEvent.objects.create(
                animal=animal,
                event_type=LifecycleEvent.EventType.BIRTH,
                event_date=animal.date_of_birth or date.today(),
                recorded_by=request.user,
            )
            # Return the success partial — dashboard stats area will pick up
            # the trigger via HX-Trigger header
            response = render(
                request,
                'livestock/partials/birth_success.html',
                {'animal': animal},
            )
            response['HX-Trigger'] = 'livestockChanged'
            return response
        # Validation errors: re-render form with errors
        return render(request, 'livestock/partials/quick_birth_form.html', {'form': form})

    form = QuickBirthForm()
    return render(request, 'livestock/partials/quick_birth_form.html', {'form': form})


@login_required
def htmx_log_mortality(request):
    """
    HTMX endpoint: log a death inline.  Returns updated mortality stats partial.
    """
    if request.method == 'POST':
        form = MortalityForm(request.POST)
        if form.is_valid():
            event = form.save(commit=False)
            event.event_type = LifecycleEvent.EventType.DEATH
            event.recorded_by = request.user
            event.save()
            response = render(
                request,
                'livestock/partials/mortality_success.html',
                {'event': event},
            )
            response['HX-Trigger'] = 'livestockChanged'
            return response
        return render(request, 'livestock/partials/mortality_form.html', {'form': form})

    form = MortalityForm()
    return render(request, 'livestock/partials/mortality_form.html', {'form': form})


@login_required
def htmx_ear_tag_alerts(request):
    """
    HTMX endpoint polled by the dashboard to refresh ear-tag alert cards.
    """
    context = {
        'ear_tag_due': Animal.objects.ear_tag_due_today(),
        'ear_tag_overdue': Animal.objects.ear_tag_overdue(),
        'ear_tag_upcoming': Animal.objects.ear_tag_upcoming(days_ahead=7),
    }
    return render(request, 'livestock/partials/ear_tag_alerts.html', context)


@login_required
def htmx_livestock_stats(request):
    """Refreshes the dashboard livestock count cards."""
    stats = {
        atype: Animal.objects.filter(animal_type=atype, status=AnimalStatus.ALIVE).count()
        for atype, _ in AnimalType.choices
    }
    total = Animal.objects.filter(status=AnimalStatus.ALIVE).count()
    deaths_today = LifecycleEvent.objects.filter(
        event_type=LifecycleEvent.EventType.DEATH,
        event_date=date.today(),
    ).count()
    return render(request, 'livestock/partials/livestock_stats.html', {
        'stats': stats,
        'total': total,
        'deaths_today': deaths_today,
        'animal_types': AnimalType.choices,
    })


@login_required
def vaccination_create(request, animal_pk):
    animal = get_object_or_404(Animal, pk=animal_pk)
    if request.method == 'POST':
        form = VaccinationForm(request.POST)
        if form.is_valid():
            vacc = form.save(commit=False)
            vacc.animal = animal
            vacc.recorded_by = request.user
            vacc.save()
            messages.success(request, 'Vaccination recorded.')
            return redirect('livestock:animal_detail', pk=animal.pk)
    else:
        form = VaccinationForm(initial={'animal': animal})
    return render(request, 'livestock/vaccination_form.html', {'form': form, 'animal': animal})


@login_required
def medication_create(request, animal_pk):
    animal = get_object_or_404(Animal, pk=animal_pk)
    if request.method == 'POST':
        form = MedicationForm(request.POST)
        if form.is_valid():
            med = form.save(commit=False)
            med.animal = animal
            med.recorded_by = request.user
            med.save()
            messages.success(request, 'Medication recorded.')
            return redirect('livestock:animal_detail', pk=animal.pk)
    else:
        form = MedicationForm(initial={'animal': animal})
    return render(request, 'livestock/medication_form.html', {'form': form, 'animal': animal})
