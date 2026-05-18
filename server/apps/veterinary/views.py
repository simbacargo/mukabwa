from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import DetailView, ListView
from django import forms

from .models import VetVisit, VetVisitAnimal
from apps.livestock.models import Animal, AnimalStatus


class VetVisitForm(forms.ModelForm):
    class Meta:
        model = VetVisit
        fields = ['doctor_name', 'clinic_or_organisation', 'visit_date', 'reason',
                  'diagnosis', 'recommendation', 'follow_up_required', 'follow_up_date',
                  'total_cost_tzs', 'payment_method', 'notes']
        widgets = {
            'visit_date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'follow_up_date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'diagnosis': forms.Textarea(attrs={'rows': 3}),
            'recommendation': forms.Textarea(attrs={'rows': 3}),
        }


class TreatmentDetailForm(forms.ModelForm):
    class Meta:
        model = VetVisitAnimal
        fields = ['animal', 'condition', 'treatment_given', 'medication_used', 'dosage', 'cost_tzs', 'outcome']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['animal'].queryset = Animal.objects.filter(
            status=AnimalStatus.ALIVE
        ).order_by('animal_type', 'tag_number')


class VetVisitListView(LoginRequiredMixin, ListView):
    model = VetVisit
    template_name = 'veterinary/visit_list.html'
    context_object_name = 'visits'
    paginate_by = 20

    def get_queryset(self):
        return VetVisit.objects.prefetch_related('animals_treated').order_by('-visit_date')


class VetVisitDetailView(LoginRequiredMixin, DetailView):
    model = VetVisit
    template_name = 'veterinary/visit_detail.html'
    context_object_name = 'visit'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['treatment_details'] = self.object.treatment_details.select_related('animal').all()
        ctx['treatment_form'] = TreatmentDetailForm()
        return ctx


@login_required
def vet_visit_create(request):
    form = VetVisitForm(request.POST or None)
    if form.is_valid():
        visit = form.save(commit=False)
        visit.recorded_by = request.user
        visit.save()
        messages.success(request, 'Vet visit recorded. Add treated animals below.')
        return redirect('veterinary:visit_detail', pk=visit.pk)
    return render(request, 'veterinary/visit_form.html', {'form': form, 'title': 'Record Vet Visit'})


@login_required
def htmx_add_treatment(request, visit_pk):
    visit = get_object_or_404(VetVisit, pk=visit_pk)
    if request.method == 'POST':
        form = TreatmentDetailForm(request.POST)
        if form.is_valid():
            detail = form.save(commit=False)
            detail.vet_visit = visit
            detail.save()
            return render(request, 'veterinary/partials/treatment_row.html', {'detail': detail})
        return render(request, 'veterinary/partials/treatment_form.html', {'form': form, 'visit': visit}, status=422)
    form = TreatmentDetailForm()
    return render(request, 'veterinary/partials/treatment_form.html', {'form': form, 'visit': visit})
