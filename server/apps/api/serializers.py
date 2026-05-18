from django.contrib.auth.models import User
from rest_framework import serializers

from apps.livestock.models import Animal, LifecycleEvent, VaccinationRecord, MedicationRecord
from apps.production.models import MilkProduction, EggProduction
from apps.feed.models import FeedStock, FeedPurchase, FeedConsumptionLog
from apps.staff.models import StaffMember, SalaryPayment, Remittance
from apps.sales.models import Sale, SaleItem
from apps.expenses.models import Expense, GeneralPurchase
from apps.vegetables.models import VegetableCrop, CropActivity, CropInputPurchase
from apps.veterinary.models import VetVisit, VetVisitAnimal


# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email']
        read_only_fields = fields


# ---------------------------------------------------------------------------
# Livestock — Animal
# ---------------------------------------------------------------------------

class AnimalListSerializer(serializers.ModelSerializer):
    age_display = serializers.CharField(read_only=True)
    ear_tag_due_date = serializers.DateField(read_only=True)
    ear_tag_days_remaining = serializers.IntegerField(read_only=True)
    animal_type_display = serializers.CharField(source='get_animal_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Animal
        fields = [
            'id', 'tag_number', 'name', 'animal_type', 'animal_type_display',
            'tracking_type', 'status', 'status_display', 'gender', 'breed',
            'is_lactating', 'batch_count', 'current_count', 'location',
            'age_display', 'ear_tag_due_date', 'ear_tag_days_remaining',
        ]


class AnimalDetailSerializer(AnimalListSerializer):
    sire_tag = serializers.CharField(source='sire.tag_number', read_only=True, default=None)
    dam_tag = serializers.CharField(source='dam.tag_number', read_only=True, default=None)
    created_by_username = serializers.CharField(source='created_by.username', read_only=True, default=None)

    class Meta(AnimalListSerializer.Meta):
        fields = AnimalListSerializer.Meta.fields + [
            'date_of_birth', 'date_of_purchase', 'purchase_price',
            'weight_kg', 'notes', 'sire_tag', 'dam_tag',
            'created_by_username', 'created_at', 'updated_at',
        ]


class AnimalWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Animal
        fields = [
            'tag_number', 'name', 'animal_type', 'gender', 'breed',
            'date_of_birth', 'date_of_purchase', 'sire', 'dam',
            'purchase_price', 'batch_count', 'current_count',
            'is_lactating', 'weight_kg', 'location', 'notes',
        ]


# ---------------------------------------------------------------------------
# Livestock — Lifecycle Event
# ---------------------------------------------------------------------------

class LifecycleEventSerializer(serializers.ModelSerializer):
    event_type_display = serializers.CharField(source='get_event_type_display', read_only=True)
    animal_tag = serializers.CharField(source='animal.tag_number', read_only=True)
    recorded_by_username = serializers.CharField(source='recorded_by.username', read_only=True, default=None)

    class Meta:
        model = LifecycleEvent
        fields = [
            'id', 'animal', 'animal_tag', 'event_type', 'event_type_display',
            'event_date', 'amount_tzs', 'cause_of_death', 'value_loss_tzs',
            'buyer_name', 'from_location', 'to_location', 'weight_kg',
            'notes', 'recorded_by_username', 'created_at',
        ]
        read_only_fields = ['recorded_by_username', 'animal_tag', 'created_at', 'event_type_display']


# ---------------------------------------------------------------------------
# Livestock — Vaccination
# ---------------------------------------------------------------------------

class VaccinationRecordSerializer(serializers.ModelSerializer):
    animal_tag = serializers.CharField(source='animal.tag_number', read_only=True)
    recorded_by_username = serializers.CharField(source='recorded_by.username', read_only=True, default=None)

    class Meta:
        model = VaccinationRecord
        fields = [
            'id', 'animal', 'animal_tag', 'vaccine_name', 'date_administered',
            'dose', 'administered_by', 'next_due_date', 'cost_tzs',
            'batch_number', 'notes', 'recorded_by_username',
        ]
        read_only_fields = ['recorded_by_username', 'animal_tag']


# ---------------------------------------------------------------------------
# Livestock — Medication
# ---------------------------------------------------------------------------

class MedicationRecordSerializer(serializers.ModelSerializer):
    animal_tag = serializers.CharField(source='animal.tag_number', read_only=True)
    recorded_by_username = serializers.CharField(source='recorded_by.username', read_only=True, default=None)
    withdrawal_end_date = serializers.DateField(read_only=True)
    in_withdrawal = serializers.BooleanField(read_only=True)

    class Meta:
        model = MedicationRecord
        fields = [
            'id', 'animal', 'animal_tag', 'medication_name', 'date_administered',
            'dosage', 'condition_treated', 'administered_by', 'duration_days',
            'cost_tzs', 'withdrawal_period_days', 'withdrawal_end_date', 'in_withdrawal',
            'notes', 'recorded_by_username',
        ]
        read_only_fields = ['recorded_by_username', 'animal_tag', 'withdrawal_end_date', 'in_withdrawal']


# ---------------------------------------------------------------------------
# Production — Milk
# ---------------------------------------------------------------------------

class MilkProductionSerializer(serializers.ModelSerializer):
    cow_tag = serializers.CharField(source='cow.tag_number', read_only=True)
    session_display = serializers.CharField(source='get_session_display', read_only=True)
    recorded_by_username = serializers.CharField(source='recorded_by.username', read_only=True, default=None)

    class Meta:
        model = MilkProduction
        fields = [
            'id', 'cow', 'cow_tag', 'date', 'session', 'session_display',
            'liters', 'notes', 'recorded_by_username', 'created_at',
        ]
        read_only_fields = ['recorded_by_username', 'cow_tag', 'session_display', 'created_at']


# ---------------------------------------------------------------------------
# Production — Eggs
# ---------------------------------------------------------------------------

class EggProductionSerializer(serializers.ModelSerializer):
    flock_tag = serializers.CharField(source='flock.tag_number', read_only=True)
    net_eggs = serializers.IntegerField(read_only=True)
    recorded_by_username = serializers.CharField(source='recorded_by.username', read_only=True, default=None)

    class Meta:
        model = EggProduction
        fields = [
            'id', 'flock', 'flock_tag', 'date', 'eggs_collected', 'eggs_broken',
            'net_eggs', 'notes', 'recorded_by_username', 'created_at',
        ]
        read_only_fields = ['recorded_by_username', 'flock_tag', 'net_eggs', 'created_at']


# ---------------------------------------------------------------------------
# Feed
# ---------------------------------------------------------------------------

class FeedStockSerializer(serializers.ModelSerializer):
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    is_low = serializers.BooleanField(read_only=True)
    status_label = serializers.CharField(read_only=True)

    class Meta:
        model = FeedStock
        fields = [
            'id', 'category', 'category_display', 'feed_name', 'unit',
            'quantity_on_hand', 'reorder_level', 'is_low', 'status_label', 'updated_at',
        ]
        read_only_fields = ['is_low', 'status_label', 'updated_at']


class FeedPurchaseSerializer(serializers.ModelSerializer):
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    recorded_by_username = serializers.CharField(source='recorded_by.username', read_only=True, default=None)

    class Meta:
        model = FeedPurchase
        fields = [
            'id', 'category', 'category_display', 'feed_name', 'quantity', 'unit',
            'cost_per_unit_tzs', 'total_cost_tzs', 'supplier', 'purchase_date',
            'notes', 'recorded_by_username', 'created_at',
        ]
        read_only_fields = ['total_cost_tzs', 'recorded_by_username', 'category_display', 'created_at']


class FeedConsumptionSerializer(serializers.ModelSerializer):
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    recorded_by_username = serializers.CharField(source='recorded_by.username', read_only=True, default=None)

    class Meta:
        model = FeedConsumptionLog
        fields = [
            'id', 'category', 'category_display', 'date', 'quantity_used', 'unit',
            'animal_group_note', 'notes', 'recorded_by_username', 'created_at',
        ]
        read_only_fields = ['recorded_by_username', 'category_display', 'created_at']


# ---------------------------------------------------------------------------
# Staff
# ---------------------------------------------------------------------------

class StaffMemberListSerializer(serializers.ModelSerializer):
    department_display = serializers.CharField(source='get_department_display', read_only=True)
    employment_type_display = serializers.CharField(source='get_employment_type_display', read_only=True)

    class Meta:
        model = StaffMember
        fields = [
            'id', 'full_name', 'phone', 'department', 'department_display',
            'job_title', 'employment_type', 'employment_type_display',
            'salary_tzs', 'is_active', 'date_joined',
        ]


class StaffMemberDetailSerializer(StaffMemberListSerializer):
    total_paid_tzs = serializers.IntegerField(read_only=True)
    months_employed = serializers.IntegerField(read_only=True)

    class Meta(StaffMemberListSerializer.Meta):
        fields = StaffMemberListSerializer.Meta.fields + [
            'national_id', 'date_left', 'notes',
            'total_paid_tzs', 'months_employed',
        ]


class StaffMemberWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = StaffMember
        fields = [
            'full_name', 'phone', 'national_id', 'department', 'job_title',
            'employment_type', 'salary_tzs', 'date_joined', 'date_left',
            'is_active', 'notes',
        ]


class SalaryPaymentSerializer(serializers.ModelSerializer):
    staff_name = serializers.CharField(source='staff.full_name', read_only=True)
    payment_method_display = serializers.CharField(source='get_payment_method_display', read_only=True)
    recorded_by_username = serializers.CharField(source='recorded_by.username', read_only=True, default=None)

    class Meta:
        model = SalaryPayment
        fields = [
            'id', 'staff', 'staff_name', 'period_month', 'period_year',
            'amount_tzs', 'payment_date', 'payment_method', 'payment_method_display',
            'reference', 'notes', 'recorded_by_username', 'created_at',
        ]
        read_only_fields = ['recorded_by_username', 'staff_name', 'payment_method_display', 'created_at']


class RemittanceSerializer(serializers.ModelSerializer):
    remittance_type_display = serializers.CharField(source='get_remittance_type_display', read_only=True)
    recorded_by_username = serializers.CharField(source='recorded_by.username', read_only=True, default=None)

    class Meta:
        model = Remittance
        fields = [
            'id', 'remittance_type', 'remittance_type_display', 'recipient_name',
            'staff', 'amount_tzs', 'remittance_date', 'payment_method',
            'purpose', 'reference', 'recorded_by_username', 'created_at',
        ]
        read_only_fields = ['recorded_by_username', 'remittance_type_display', 'created_at']


# ---------------------------------------------------------------------------
# Sales
# ---------------------------------------------------------------------------

class SaleItemSerializer(serializers.ModelSerializer):
    product_type_display = serializers.CharField(source='get_product_type_display', read_only=True)

    class Meta:
        model = SaleItem
        fields = [
            'id', 'sale', 'product_type', 'product_type_display', 'description',
            'quantity', 'unit', 'unit_price_tzs', 'line_total_tzs', 'animal',
        ]
        read_only_fields = ['line_total_tzs', 'product_type_display']


class SaleListSerializer(serializers.ModelSerializer):
    balance_due_tzs = serializers.IntegerField(read_only=True)
    is_paid = serializers.BooleanField(read_only=True)
    recorded_by_username = serializers.CharField(source='recorded_by.username', read_only=True, default=None)

    class Meta:
        model = Sale
        fields = [
            'id', 'sale_date', 'buyer_name', 'buyer_phone', 'payment_method',
            'total_amount_tzs', 'amount_received_tzs', 'balance_due_tzs', 'is_paid',
            'recorded_by_username', 'created_at',
        ]


class SaleDetailSerializer(SaleListSerializer):
    items = SaleItemSerializer(many=True, read_only=True)

    class Meta(SaleListSerializer.Meta):
        fields = SaleListSerializer.Meta.fields + ['notes', 'items', 'updated_at']


class SaleWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sale
        fields = [
            'sale_date', 'buyer_name', 'buyer_phone',
            'payment_method', 'amount_received_tzs', 'notes',
        ]


# ---------------------------------------------------------------------------
# Expenses
# ---------------------------------------------------------------------------

class ExpenseSerializer(serializers.ModelSerializer):
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    recorded_by_username = serializers.CharField(source='recorded_by.username', read_only=True, default=None)

    class Meta:
        model = Expense
        fields = [
            'id', 'category', 'category_display', 'description', 'amount_tzs',
            'expense_date', 'payment_method', 'supplier_or_payee',
            'receipt_reference', 'notes', 'recorded_by_username', 'created_at',
        ]
        read_only_fields = ['recorded_by_username', 'category_display', 'created_at']


class GeneralPurchaseSerializer(serializers.ModelSerializer):
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    recorded_by_username = serializers.CharField(source='recorded_by.username', read_only=True, default=None)

    class Meta:
        model = GeneralPurchase
        fields = [
            'id', 'category', 'category_display', 'item_name', 'quantity', 'unit',
            'unit_cost_tzs', 'total_cost_tzs', 'supplier', 'purchase_date',
            'payment_method', 'notes', 'recorded_by_username', 'created_at',
        ]
        read_only_fields = ['total_cost_tzs', 'recorded_by_username', 'category_display', 'created_at']


# ---------------------------------------------------------------------------
# Vegetables
# ---------------------------------------------------------------------------

class CropActivitySerializer(serializers.ModelSerializer):
    activity_type_display = serializers.CharField(source='get_activity_type_display', read_only=True)
    recorded_by_username = serializers.CharField(source='recorded_by.username', read_only=True, default=None)

    class Meta:
        model = CropActivity
        fields = [
            'id', 'crop', 'activity_type', 'activity_type_display', 'activity_date',
            'chemical_name', 'chemical_quantity', 'fertilizer_name',
            'fertilizer_quantity_kg', 'cost_tzs', 'performed_by',
            'notes', 'recorded_by_username', 'created_at',
        ]
        read_only_fields = ['recorded_by_username', 'activity_type_display', 'created_at']


class CropInputPurchaseSerializer(serializers.ModelSerializer):
    input_category_display = serializers.CharField(source='get_input_category_display', read_only=True)
    recorded_by_username = serializers.CharField(source='recorded_by.username', read_only=True, default=None)

    class Meta:
        model = CropInputPurchase
        fields = [
            'id', 'crop', 'input_category', 'input_category_display', 'item_name',
            'quantity', 'unit', 'unit_cost_tzs', 'total_cost_tzs', 'supplier',
            'purchase_date', 'notes', 'recorded_by_username', 'created_at',
        ]
        read_only_fields = ['total_cost_tzs', 'recorded_by_username', 'input_category_display', 'created_at']


class VegetableCropListSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    days_since_planting = serializers.IntegerField(read_only=True)
    days_to_harvest = serializers.IntegerField(read_only=True)

    class Meta:
        model = VegetableCrop
        fields = [
            'id', 'name', 'variety', 'field_section', 'area_acres',
            'planting_date', 'expected_harvest_date', 'status', 'status_display',
            'days_since_planting', 'days_to_harvest',
        ]


class VegetableCropDetailSerializer(VegetableCropListSerializer):
    activities = CropActivitySerializer(many=True, read_only=True)
    input_purchases = CropInputPurchaseSerializer(many=True, read_only=True)
    created_by_username = serializers.CharField(source='created_by.username', read_only=True, default=None)

    class Meta(VegetableCropListSerializer.Meta):
        fields = VegetableCropListSerializer.Meta.fields + [
            'actual_harvest_date', 'yield_kg', 'revenue_tzs', 'notes',
            'created_by_username', 'created_at', 'updated_at',
            'activities', 'input_purchases',
        ]


class VegetableCropWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = VegetableCrop
        fields = [
            'name', 'variety', 'field_section', 'area_acres',
            'planting_date', 'expected_harvest_date', 'actual_harvest_date',
            'status', 'yield_kg', 'revenue_tzs', 'notes',
        ]


# ---------------------------------------------------------------------------
# Veterinary
# ---------------------------------------------------------------------------

class VetVisitAnimalSerializer(serializers.ModelSerializer):
    animal_tag = serializers.CharField(source='animal.tag_number', read_only=True)
    animal_name = serializers.CharField(source='animal.name', read_only=True)

    class Meta:
        model = VetVisitAnimal
        fields = [
            'id', 'vet_visit', 'animal', 'animal_tag', 'animal_name',
            'condition', 'treatment_given', 'medication_used',
            'dosage', 'cost_tzs', 'outcome',
        ]
        read_only_fields = ['animal_tag', 'animal_name']


class VetVisitListSerializer(serializers.ModelSerializer):
    is_follow_up_due = serializers.BooleanField(read_only=True)
    recorded_by_username = serializers.CharField(source='recorded_by.username', read_only=True, default=None)

    class Meta:
        model = VetVisit
        fields = [
            'id', 'doctor_name', 'clinic_or_organisation', 'visit_date',
            'reason', 'follow_up_required', 'follow_up_date', 'is_follow_up_due',
            'total_cost_tzs', 'payment_method', 'recorded_by_username', 'created_at',
        ]


class VetVisitDetailSerializer(VetVisitListSerializer):
    treatment_details = VetVisitAnimalSerializer(many=True, read_only=True)

    class Meta(VetVisitListSerializer.Meta):
        fields = VetVisitListSerializer.Meta.fields + [
            'diagnosis', 'recommendation', 'notes',
            'treatment_details', 'updated_at',
        ]


class VetVisitWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = VetVisit
        fields = [
            'doctor_name', 'clinic_or_organisation', 'visit_date', 'reason',
            'diagnosis', 'recommendation', 'follow_up_required', 'follow_up_date',
            'total_cost_tzs', 'payment_method', 'notes',
        ]
