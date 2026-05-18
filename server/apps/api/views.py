from datetime import date

from django.db.models import Sum
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets, filters
from rest_framework.decorators import api_view, action
from rest_framework.response import Response

import django_filters

from apps.livestock.models import Animal, LifecycleEvent, VaccinationRecord, MedicationRecord
from apps.production.models import MilkProduction, EggProduction
from apps.feed.models import FeedStock, FeedPurchase, FeedConsumptionLog
from apps.staff.models import StaffMember, SalaryPayment, Remittance
from apps.sales.models import Sale, SaleItem
from apps.expenses.models import Expense, GeneralPurchase
from apps.vegetables.models import VegetableCrop, CropActivity, CropInputPurchase
from apps.veterinary.models import VetVisit, VetVisitAnimal

from .serializers import (
    UserSerializer,
    AnimalListSerializer, AnimalDetailSerializer, AnimalWriteSerializer,
    LifecycleEventSerializer,
    VaccinationRecordSerializer,
    MedicationRecordSerializer,
    MilkProductionSerializer,
    EggProductionSerializer,
    FeedStockSerializer, FeedPurchaseSerializer, FeedConsumptionSerializer,
    StaffMemberListSerializer, StaffMemberDetailSerializer, StaffMemberWriteSerializer,
    SalaryPaymentSerializer,
    RemittanceSerializer,
    SaleListSerializer, SaleDetailSerializer, SaleWriteSerializer,
    SaleItemSerializer,
    ExpenseSerializer,
    GeneralPurchaseSerializer,
    VegetableCropListSerializer, VegetableCropDetailSerializer, VegetableCropWriteSerializer,
    CropActivitySerializer, CropInputPurchaseSerializer,
    VetVisitListSerializer, VetVisitDetailSerializer, VetVisitWriteSerializer,
    VetVisitAnimalSerializer,
)


# ---------------------------------------------------------------------------
# Auth helpers
# ---------------------------------------------------------------------------

@api_view(['GET'])
def me(request):
    return Response(UserSerializer(request.user).data)


# ---------------------------------------------------------------------------
# Dashboard stats
# ---------------------------------------------------------------------------

@api_view(['GET'])
def dashboard_stats(request):
    today = date.today()
    from apps.livestock.models import AnimalStatus
    data = {
        'total_alive': Animal.objects.filter(status=AnimalStatus.ALIVE).count(),
        'today_milk_liters': float(
            MilkProduction.objects.filter(date=today).aggregate(t=Sum('liters'))['t'] or 0
        ),
        'today_eggs': EggProduction.objects.filter(date=today).aggregate(
            t=Sum('eggs_collected'))['t'] or 0,
        'today_revenue_tzs': Sale.objects.filter(sale_date=today).aggregate(
            t=Sum('total_amount_tzs'))['t'] or 0,
        'deaths_today': LifecycleEvent.objects.filter(
            event_date=today, event_type=LifecycleEvent.EventType.DEATH
        ).count(),
        'low_feed_count': sum(1 for s in FeedStock.objects.all() if s.is_low),
    }
    return Response(data)


# ---------------------------------------------------------------------------
# Filter classes
# ---------------------------------------------------------------------------

class AnimalFilter(django_filters.FilterSet):
    class Meta:
        model = Animal
        fields = {
            'animal_type': ['exact'],
            'status': ['exact'],
            'gender': ['exact'],
            'is_lactating': ['exact'],
            'location': ['icontains'],
        }


class MilkFilter(django_filters.FilterSet):
    date_from = django_filters.DateFilter(field_name='date', lookup_expr='gte')
    date_to = django_filters.DateFilter(field_name='date', lookup_expr='lte')

    class Meta:
        model = MilkProduction
        fields = ['cow', 'session', 'date_from', 'date_to']


class EggFilter(django_filters.FilterSet):
    date_from = django_filters.DateFilter(field_name='date', lookup_expr='gte')
    date_to = django_filters.DateFilter(field_name='date', lookup_expr='lte')

    class Meta:
        model = EggProduction
        fields = ['flock', 'date_from', 'date_to']


class SaleFilter(django_filters.FilterSet):
    date_from = django_filters.DateFilter(field_name='sale_date', lookup_expr='gte')
    date_to = django_filters.DateFilter(field_name='sale_date', lookup_expr='lte')

    class Meta:
        model = Sale
        fields = ['payment_method', 'date_from', 'date_to']


class ExpenseFilter(django_filters.FilterSet):
    date_from = django_filters.DateFilter(field_name='expense_date', lookup_expr='gte')
    date_to = django_filters.DateFilter(field_name='expense_date', lookup_expr='lte')

    class Meta:
        model = Expense
        fields = ['category', 'payment_method', 'date_from', 'date_to']


class VetVisitFilter(django_filters.FilterSet):
    date_from = django_filters.DateFilter(field_name='visit_date', lookup_expr='gte')
    date_to = django_filters.DateFilter(field_name='visit_date', lookup_expr='lte')

    class Meta:
        model = VetVisit
        fields = ['follow_up_required', 'date_from', 'date_to']


# ---------------------------------------------------------------------------
# Livestock ViewSets
# ---------------------------------------------------------------------------

class AnimalViewSet(viewsets.ModelViewSet):
    queryset = Animal.objects.select_related('sire', 'dam', 'created_by').order_by('animal_type', 'tag_number')
    filterset_class = AnimalFilter
    search_fields = ['tag_number', 'name', 'breed', 'location']
    ordering_fields = ['tag_number', 'animal_type', 'status', 'date_of_birth']

    def get_serializer_class(self):
        if self.action == 'list':
            return AnimalListSerializer
        if self.action in ('create', 'update', 'partial_update'):
            return AnimalWriteSerializer
        return AnimalDetailSerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=False, methods=['get'])
    def ear_tag_alerts(self, request):
        return Response({
            'due_today': AnimalListSerializer(Animal.objects.ear_tag_due_today(), many=True).data,
            'overdue': AnimalListSerializer(Animal.objects.ear_tag_overdue(), many=True).data,
            'upcoming': AnimalListSerializer(Animal.objects.ear_tag_upcoming(), many=True).data,
        })

    @action(detail=False, methods=['get'])
    def lactating(self, request):
        qs = Animal.objects.lactating()
        return Response(AnimalListSerializer(qs, many=True).data)


class LifecycleEventViewSet(viewsets.ModelViewSet):
    queryset = LifecycleEvent.objects.select_related('animal', 'recorded_by').order_by('-event_date')
    serializer_class = LifecycleEventSerializer
    filterset_fields = ['animal', 'event_type']
    search_fields = ['buyer_name', 'cause_of_death', 'notes']
    ordering_fields = ['event_date', 'created_at']

    def perform_create(self, serializer):
        serializer.save(recorded_by=self.request.user)


class VaccinationRecordViewSet(viewsets.ModelViewSet):
    queryset = VaccinationRecord.objects.select_related('animal', 'recorded_by').order_by('-date_administered')
    serializer_class = VaccinationRecordSerializer
    filterset_fields = ['animal']
    search_fields = ['vaccine_name', 'administered_by']
    ordering_fields = ['date_administered', 'next_due_date']

    def perform_create(self, serializer):
        serializer.save(recorded_by=self.request.user)


class MedicationRecordViewSet(viewsets.ModelViewSet):
    queryset = MedicationRecord.objects.select_related('animal', 'recorded_by').order_by('-date_administered')
    serializer_class = MedicationRecordSerializer
    filterset_fields = ['animal']
    search_fields = ['medication_name', 'condition_treated', 'administered_by']
    ordering_fields = ['date_administered']

    def perform_create(self, serializer):
        serializer.save(recorded_by=self.request.user)


# ---------------------------------------------------------------------------
# Production ViewSets
# ---------------------------------------------------------------------------

class MilkProductionViewSet(viewsets.ModelViewSet):
    queryset = MilkProduction.objects.select_related('cow', 'recorded_by').order_by('-date', 'session')
    serializer_class = MilkProductionSerializer
    filterset_class = MilkFilter
    search_fields = ['cow__tag_number', 'cow__name', 'notes']
    ordering_fields = ['date', 'liters']

    def perform_create(self, serializer):
        serializer.save(recorded_by=self.request.user)

    @action(detail=False, methods=['get'])
    def daily_summary(self, request):
        target = request.query_params.get('date', str(date.today()))
        qs = MilkProduction.objects.filter(date=target)
        total = float(qs.aggregate(t=Sum('liters'))['t'] or 0)
        return Response({
            'date': target,
            'total_liters': total,
            'record_count': qs.count(),
            'records': MilkProductionSerializer(qs, many=True).data,
        })


class EggProductionViewSet(viewsets.ModelViewSet):
    queryset = EggProduction.objects.select_related('flock', 'recorded_by').order_by('-date')
    serializer_class = EggProductionSerializer
    filterset_class = EggFilter
    search_fields = ['flock__tag_number', 'notes']
    ordering_fields = ['date', 'eggs_collected']

    def perform_create(self, serializer):
        serializer.save(recorded_by=self.request.user)


# ---------------------------------------------------------------------------
# Feed ViewSets
# ---------------------------------------------------------------------------

class FeedStockViewSet(viewsets.ModelViewSet):
    queryset = FeedStock.objects.all()
    serializer_class = FeedStockSerializer
    filterset_fields = ['category']
    ordering_fields = ['category', 'quantity_on_hand']

    @action(detail=False, methods=['get'])
    def low_stock(self, request):
        low = [s for s in FeedStock.objects.all() if s.is_low]
        return Response(FeedStockSerializer(low, many=True).data)


class FeedPurchaseViewSet(viewsets.ModelViewSet):
    queryset = FeedPurchase.objects.select_related('recorded_by').order_by('-purchase_date')
    serializer_class = FeedPurchaseSerializer
    filterset_fields = ['category']
    search_fields = ['feed_name', 'supplier']
    ordering_fields = ['purchase_date', 'total_cost_tzs']

    def perform_create(self, serializer):
        serializer.save(recorded_by=self.request.user)


class FeedConsumptionViewSet(viewsets.ModelViewSet):
    queryset = FeedConsumptionLog.objects.select_related('recorded_by').order_by('-date')
    serializer_class = FeedConsumptionSerializer
    filterset_fields = ['category']
    search_fields = ['animal_group_note', 'notes']
    ordering_fields = ['date', 'quantity_used']

    def perform_create(self, serializer):
        serializer.save(recorded_by=self.request.user)


# ---------------------------------------------------------------------------
# Staff ViewSets
# ---------------------------------------------------------------------------

class StaffMemberViewSet(viewsets.ModelViewSet):
    queryset = StaffMember.objects.order_by('department', 'full_name')
    filterset_fields = ['department', 'employment_type', 'is_active']
    search_fields = ['full_name', 'phone', 'job_title']
    ordering_fields = ['full_name', 'department', 'date_joined']

    def get_serializer_class(self):
        if self.action == 'list':
            return StaffMemberListSerializer
        if self.action in ('create', 'update', 'partial_update'):
            return StaffMemberWriteSerializer
        return StaffMemberDetailSerializer


class SalaryPaymentViewSet(viewsets.ModelViewSet):
    queryset = SalaryPayment.objects.select_related('staff', 'recorded_by').order_by('-period_year', '-period_month')
    serializer_class = SalaryPaymentSerializer
    filterset_fields = ['staff', 'period_year', 'period_month', 'payment_method']
    ordering_fields = ['payment_date', 'period_year', 'period_month']

    def perform_create(self, serializer):
        serializer.save(recorded_by=self.request.user)


class RemittanceViewSet(viewsets.ModelViewSet):
    queryset = Remittance.objects.select_related('staff', 'recorded_by').order_by('-remittance_date')
    serializer_class = RemittanceSerializer
    filterset_fields = ['remittance_type', 'payment_method', 'staff']
    search_fields = ['recipient_name', 'purpose', 'reference']
    ordering_fields = ['remittance_date', 'amount_tzs']

    def perform_create(self, serializer):
        serializer.save(recorded_by=self.request.user)


# ---------------------------------------------------------------------------
# Sales ViewSets
# ---------------------------------------------------------------------------

class SaleViewSet(viewsets.ModelViewSet):
    queryset = Sale.objects.select_related('recorded_by').prefetch_related('items').order_by('-sale_date')
    filterset_class = SaleFilter
    search_fields = ['buyer_name', 'buyer_phone', 'notes']
    ordering_fields = ['sale_date', 'total_amount_tzs']

    def get_serializer_class(self):
        if self.action == 'list':
            return SaleListSerializer
        if self.action in ('create', 'update', 'partial_update'):
            return SaleWriteSerializer
        return SaleDetailSerializer

    def perform_create(self, serializer):
        serializer.save(recorded_by=self.request.user)


class SaleItemViewSet(viewsets.ModelViewSet):
    queryset = SaleItem.objects.select_related('sale', 'animal').order_by('-sale__sale_date')
    serializer_class = SaleItemSerializer
    filterset_fields = ['sale', 'product_type']
    ordering_fields = ['line_total_tzs']


# ---------------------------------------------------------------------------
# Expenses ViewSets
# ---------------------------------------------------------------------------

class ExpenseViewSet(viewsets.ModelViewSet):
    queryset = Expense.objects.select_related('recorded_by').order_by('-expense_date')
    serializer_class = ExpenseSerializer
    filterset_class = ExpenseFilter
    search_fields = ['description', 'supplier_or_payee', 'receipt_reference']
    ordering_fields = ['expense_date', 'amount_tzs']

    def perform_create(self, serializer):
        serializer.save(recorded_by=self.request.user)


class GeneralPurchaseViewSet(viewsets.ModelViewSet):
    queryset = GeneralPurchase.objects.select_related('recorded_by').order_by('-purchase_date')
    serializer_class = GeneralPurchaseSerializer
    filterset_fields = ['category', 'payment_method']
    search_fields = ['item_name', 'supplier']
    ordering_fields = ['purchase_date', 'total_cost_tzs']

    def perform_create(self, serializer):
        serializer.save(recorded_by=self.request.user)


# ---------------------------------------------------------------------------
# Vegetables ViewSets
# ---------------------------------------------------------------------------

class VegetableCropViewSet(viewsets.ModelViewSet):
    queryset = VegetableCrop.objects.select_related('created_by').prefetch_related(
        'activities', 'input_purchases'
    ).order_by('-planting_date')
    filterset_fields = ['status']
    search_fields = ['name', 'variety', 'field_section']
    ordering_fields = ['planting_date', 'expected_harvest_date', 'name']

    def get_serializer_class(self):
        if self.action == 'list':
            return VegetableCropListSerializer
        if self.action in ('create', 'update', 'partial_update'):
            return VegetableCropWriteSerializer
        return VegetableCropDetailSerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class CropActivityViewSet(viewsets.ModelViewSet):
    queryset = CropActivity.objects.select_related('crop', 'recorded_by').order_by('-activity_date')
    serializer_class = CropActivitySerializer
    filterset_fields = ['crop', 'activity_type']
    search_fields = ['performed_by', 'chemical_name', 'fertilizer_name', 'notes']
    ordering_fields = ['activity_date', 'cost_tzs']

    def perform_create(self, serializer):
        serializer.save(recorded_by=self.request.user)


class CropInputPurchaseViewSet(viewsets.ModelViewSet):
    queryset = CropInputPurchase.objects.select_related('crop', 'recorded_by').order_by('-purchase_date')
    serializer_class = CropInputPurchaseSerializer
    filterset_fields = ['crop', 'input_category']
    search_fields = ['item_name', 'supplier']
    ordering_fields = ['purchase_date', 'total_cost_tzs']

    def perform_create(self, serializer):
        serializer.save(recorded_by=self.request.user)


# ---------------------------------------------------------------------------
# Veterinary ViewSets
# ---------------------------------------------------------------------------

class VetVisitViewSet(viewsets.ModelViewSet):
    queryset = VetVisit.objects.select_related('recorded_by').prefetch_related(
        'treatment_details__animal'
    ).order_by('-visit_date')
    filterset_class = VetVisitFilter
    search_fields = ['doctor_name', 'clinic_or_organisation', 'reason', 'diagnosis']
    ordering_fields = ['visit_date', 'total_cost_tzs']

    def get_serializer_class(self):
        if self.action == 'list':
            return VetVisitListSerializer
        if self.action in ('create', 'update', 'partial_update'):
            return VetVisitWriteSerializer
        return VetVisitDetailSerializer

    def perform_create(self, serializer):
        serializer.save(recorded_by=self.request.user)

    @action(detail=False, methods=['get'])
    def follow_ups_due(self, request):
        today = date.today()
        qs = VetVisit.objects.filter(
            follow_up_required=True,
            follow_up_date__lte=today,
        )
        return Response(VetVisitListSerializer(qs, many=True).data)


class VetVisitAnimalViewSet(viewsets.ModelViewSet):
    queryset = VetVisitAnimal.objects.select_related('vet_visit', 'animal').order_by('-vet_visit__visit_date')
    serializer_class = VetVisitAnimalSerializer
    filterset_fields = ['vet_visit', 'animal']
    search_fields = ['condition', 'treatment_given', 'medication_used']
