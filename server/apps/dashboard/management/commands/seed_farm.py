"""
Management command: python manage.py seed_farm

Seeds the database with realistic sample data for Tanzania.
Safe to run multiple times (uses get_or_create throughout).
"""

from datetime import date, timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User


class Command(BaseCommand):
    help = 'Seeds the database with sample farm data for development/demo.'

    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING('🌾 Seeding Mukabwa Farm data…'))

        self._create_superuser()
        self._create_feed_stocks()
        self._create_animals()
        self._create_milk_records()
        self._create_egg_records()
        self._create_staff()
        self._create_sales()
        self._create_expenses()
        self._create_crops()

        self.stdout.write(self.style.SUCCESS('✅ Seed data loaded successfully!'))

    # ------------------------------------------------------------------

    def _create_superuser(self):
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@mukabwafarm.co.tz', 'admin1234')
            self.stdout.write('  → Superuser: admin / admin1234')
        else:
            self.stdout.write('  → Superuser already exists, skipping.')

    def _create_feed_stocks(self):
        from apps.feed.models import FeedStock, FeedCategory, FeedUnit
        feeds = [
            ('DAIRY', 'Unga wa Ng\'ombe (Dairy Meal)', FeedUnit.KG, 500, 100),
            ('POULTRY', 'Layers Mash Premium', FeedUnit.KG, 300, 50),
            ('BULL', 'Bull Fattening Pellets', FeedUnit.KG, 200, 50),
            ('PIG', 'Pig Grower Meal', FeedUnit.KG, 150, 30),
            ('GENERAL', 'Hay / Silage (General)', FeedUnit.KG, 1000, 200),
        ]
        for cat, name, unit, qty, reorder in feeds:
            stock, created = FeedStock.objects.get_or_create(
                category=cat,
                defaults={'feed_name': name, 'unit': unit,
                          'quantity_on_hand': qty, 'reorder_level': reorder}
            )
            if created:
                self.stdout.write(f'  → Feed stock: {name}')

    def _create_animals(self):
        from apps.livestock.models import Animal, AnimalType, Gender, AnimalStatus

        animals_data = [
            # tag, type, name, gender, dob, status, is_lactating, purchase_price
            ('COW-001', 'COW', 'Maziwa', 'F', date(2020, 3, 15), 'ALIVE', True,  1200000),
            ('COW-002', 'COW', 'Amina',  'F', date(2019, 7, 20), 'ALIVE', True,  1100000),
            ('COW-003', 'COW', 'Bahati', 'F', date(2021, 1, 5),  'ALIVE', False, 950000),
            ('COW-004', 'COW', 'Simba',  'M', date(2018, 11, 3), 'ALIVE', False, 2000000),
            # A calf born 21 days ago — should trigger ear-tag alert
            ('COW-005', 'COW', 'Ndoto',  'F', date.today() - timedelta(days=21), 'ALIVE', False, 0),
            # A calf born 2 days ago — upcoming
            ('COW-006', 'COW', None,     'M', date.today() - timedelta(days=2), 'ALIVE', False, 0),
            ('PIG-001', 'PIG', 'Nguruwe', 'F', date(2022, 5, 10), 'ALIVE', False, 180000),
            ('PIG-002', 'PIG', None,      'M', date(2021, 8, 22), 'ALIVE', False, 200000),
            ('GOAT-001', 'GOAT', 'Mbuzi', 'F', date(2022, 2, 14), 'ALIVE', False, 80000),
        ]

        for tag, atype, name, gender, dob, status, lactating, price in animals_data:
            animal, created = Animal.objects.get_or_create(
                tag_number=tag,
                defaults={
                    'animal_type': atype,
                    'name': name or '',
                    'gender': gender,
                    'date_of_birth': dob,
                    'status': status,
                    'is_lactating': lactating,
                    'purchase_price': price,
                    'location': 'Main Pen',
                }
            )
            if created:
                self.stdout.write(f'  → Animal: {tag} ({atype})')

        # Poultry batches
        batches = [
            ('CHICK-BATCH-01', 'CHICKEN', 500, 450),
            ('CHICK-BATCH-02', 'CHICKEN', 200, 195),
            ('DUCK-BATCH-01',  'DUCK',    100, 98),
        ]
        for tag, atype, total, current in batches:
            animal, created = Animal.objects.get_or_create(
                tag_number=tag,
                defaults={
                    'animal_type': atype,
                    'gender': 'F',
                    'batch_count': total,
                    'current_count': current,
                    'status': 'ALIVE',
                    'location': 'Poultry House A',
                    'date_of_birth': date(2024, 1, 15),
                }
            )
            if created:
                self.stdout.write(f'  → Batch: {tag}')

    def _create_milk_records(self):
        from apps.livestock.models import Animal, AnimalType, Gender, AnimalStatus
        from apps.production.models import MilkProduction, MilkingSession

        lactating = Animal.objects.filter(
            animal_type=AnimalType.COW, gender=Gender.FEMALE,
            is_lactating=True, status=AnimalStatus.ALIVE,
        )
        if not lactating.exists():
            return

        today = date.today()
        for days_back in range(7):
            record_date = today - timedelta(days=days_back)
            for cow in lactating:
                for session, liters in [('AM', 8.5), ('PM', 6.0)]:
                    MilkProduction.objects.get_or_create(
                        cow=cow,
                        date=record_date,
                        session=session,
                        defaults={'liters': liters + (cow.pk % 3)},
                    )
        self.stdout.write('  → Milk records (7 days)')

    def _create_egg_records(self):
        from apps.livestock.models import Animal, AnimalType, AnimalStatus
        from apps.production.models import EggProduction

        flocks = Animal.objects.filter(
            animal_type__in=[AnimalType.CHICKEN, AnimalType.DUCK],
            status=AnimalStatus.ALIVE,
        )
        today = date.today()
        for days_back in range(7):
            record_date = today - timedelta(days=days_back)
            for flock in flocks:
                EggProduction.objects.get_or_create(
                    flock=flock,
                    date=record_date,
                    defaults={'eggs_collected': flock.current_count // 2, 'eggs_broken': 3},
                )
        self.stdout.write('  → Egg records (7 days)')

    def _create_staff(self):
        from apps.staff.models import StaffMember, Department, EmploymentType

        staff_data = [
            ('Juma Hassan', 'POULTRY', 'Poultry Worker', 'PERMANENT', 350000),
            ('Fatuma Ali',  'KITCHEN', 'Kitchen Staff',   'PERMANENT', 300000),
            ('Omari Said',  'SECURITY','Security Guard',  'PERMANENT', 400000),
            ('Grace Mwenda','MANAGEMENT','Farm Manager',  'PERMANENT', 800000),
            ('Patrick Ng\'ang\'a', 'MISC', 'General Labour', 'CASUAL', 15000),
        ]
        for name, dept, title, etype, salary in staff_data:
            member, created = StaffMember.objects.get_or_create(
                full_name=name,
                defaults={
                    'department': dept, 'job_title': title,
                    'employment_type': etype, 'salary_tzs': salary,
                    'date_joined': date(2023, 1, 1),
                }
            )
            if created:
                self.stdout.write(f'  → Staff: {name}')

    def _create_sales(self):
        from apps.sales.models import Sale, SaleItem, ProductType

        if Sale.objects.exists():
            return

        sale = Sale.objects.create(
            sale_date=date.today(),
            buyer_name='Mama Mboga Market',
            payment_method='CASH',
        )
        SaleItem.objects.create(
            sale=sale,
            product_type='MILK',
            description='Fresh whole milk',
            quantity=30,
            unit='litres',
            unit_price_tzs=1200,
        )
        SaleItem.objects.create(
            sale=sale,
            product_type='EGGS',
            description='Fresh eggs',
            quantity=10,
            unit='trays (30 eggs)',
            unit_price_tzs=7000,
        )
        sale.refresh_from_db()
        self.stdout.write(f'  → Sale #{sale.pk}: TZS {sale.total_amount_tzs:,}')

    def _create_expenses(self):
        from apps.expenses.models import Expense, ExpenseCategory

        if Expense.objects.exists():
            return

        expenses_data = [
            ('VET', 'Deworm all cattle', 85000),
            ('FEED', 'Dairy meal purchase', 450000),
            ('TRANSPORT', 'Transport to market', 30000),
        ]
        for cat, desc, amount in expenses_data:
            Expense.objects.create(
                category=cat,
                description=desc,
                amount_tzs=amount,
                expense_date=date.today(),
            )
        self.stdout.write('  → Expenses sample data')

    def _create_crops(self):
        from apps.vegetables.models import VegetableCrop, CropStatus

        crops_data = [
            ('Tomatoes', 'Roma F1', 'Field A', date(2025, 1, 10), date(2025, 4, 10), 'GROWING'),
            ('Onions', 'Red Creole', 'Field B', date(2024, 11, 1), date(2025, 3, 1), 'HARVESTED'),
            ('Cabbage', 'Gloria F1', 'Field C', date(2025, 2, 1), date(2025, 5, 15), 'GROWING'),
        ]
        for name, variety, field, plant, harvest, status in crops_data:
            crop, created = VegetableCrop.objects.get_or_create(
                name=name,
                field_section=field,
                defaults={
                    'variety': variety,
                    'planting_date': plant,
                    'expected_harvest_date': harvest,
                    'status': status,
                }
            )
            if created:
                self.stdout.write(f'  → Crop: {name} in {field}')
