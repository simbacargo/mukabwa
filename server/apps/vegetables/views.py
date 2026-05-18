from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import DetailView, ListView
from django import forms

from .models import VegetableCrop, CropActivity, CropInputPurchase, CropStatus


class CropForm(forms.ModelForm):
    class Meta:
        model = VegetableCrop
        fields = ['name', 'variety', 'field_section', 'area_acres', 'planting_date',
                  'expected_harvest_date', 'status', 'yield_kg', 'revenue_tzs', 'notes']
        widgets = {
            'planting_date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'expected_harvest_date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        }


class ActivityForm(forms.ModelForm):
    class Meta:
        model = CropActivity
        fields = ['activity_type', 'activity_date', 'chemical_name', 'chemical_quantity',
                  'fertilizer_name', 'fertilizer_quantity_kg', 'cost_tzs', 'performed_by', 'notes']
        widgets = {'activity_date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')}


class InputPurchaseForm(forms.ModelForm):
    class Meta:
        model = CropInputPurchase
        fields = ['input_category', 'item_name', 'quantity', 'unit', 'unit_cost_tzs', 'supplier', 'purchase_date', 'notes']
        widgets = {'purchase_date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')}


class CropListView(LoginRequiredMixin, ListView):
    model = VegetableCrop
    template_name = 'vegetables/crop_list.html'
    context_object_name = 'crops'

    def get_queryset(self):
        qs = VegetableCrop.objects.order_by('-planting_date')
        status = self.request.GET.get('status')
        if status:
            qs = qs.filter(status=status)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['status_choices'] = CropStatus.choices
        ctx['current_status'] = self.request.GET.get('status', '')
        return ctx


class CropDetailView(LoginRequiredMixin, DetailView):
    model = VegetableCrop
    template_name = 'vegetables/crop_detail.html'
    context_object_name = 'crop'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['activities'] = self.object.activities.all()
        ctx['inputs'] = self.object.input_purchases.all()
        ctx['activity_form'] = ActivityForm()
        ctx['input_form'] = InputPurchaseForm()
        return ctx


@login_required
def crop_create(request):
    form = CropForm(request.POST or None)
    if form.is_valid():
        crop = form.save(commit=False)
        crop.created_by = request.user
        crop.save()
        messages.success(request, f'Crop "{crop.name}" added.')
        return redirect('vegetables:crop_detail', pk=crop.pk)
    return render(request, 'vegetables/crop_form.html', {'form': form, 'title': 'Add Crop'})


@login_required
def crop_edit(request, pk):
    crop = get_object_or_404(VegetableCrop, pk=pk)
    form = CropForm(request.POST or None, instance=crop)
    if form.is_valid():
        form.save()
        messages.success(request, 'Crop updated.')
        return redirect('vegetables:crop_detail', pk=crop.pk)
    return render(request, 'vegetables/crop_form.html', {'form': form, 'title': 'Edit Crop', 'crop': crop})


@login_required
def htmx_add_activity(request, crop_pk):
    crop = get_object_or_404(VegetableCrop, pk=crop_pk)
    if request.method == 'POST':
        form = ActivityForm(request.POST)
        if form.is_valid():
            activity = form.save(commit=False)
            activity.crop = crop
            activity.recorded_by = request.user
            activity.save()
            return render(request, 'vegetables/partials/activity_row.html', {'activity': activity})
        return render(request, 'vegetables/partials/activity_form.html', {'form': form, 'crop': crop}, status=422)
    form = ActivityForm()
    return render(request, 'vegetables/partials/activity_form.html', {'form': form, 'crop': crop})


@login_required
def htmx_add_input(request, crop_pk):
    crop = get_object_or_404(VegetableCrop, pk=crop_pk)
    if request.method == 'POST':
        form = InputPurchaseForm(request.POST)
        if form.is_valid():
            inp = form.save(commit=False)
            inp.crop = crop
            inp.recorded_by = request.user
            inp.save()
            return render(request, 'vegetables/partials/input_row.html', {'input': inp})
        return render(request, 'vegetables/partials/input_form.html', {'form': form, 'crop': crop}, status=422)
    form = InputPurchaseForm()
    return render(request, 'vegetables/partials/input_form.html', {'form': form, 'crop': crop})
