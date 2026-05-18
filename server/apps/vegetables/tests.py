from datetime import date, timedelta

from django.test import TestCase

from .models import VegetableCrop, CropActivity, CropInputPurchase, CropStatus, ActivityType


def make_crop(name='Tomatoes', status='GROWING', planting=None, harvest=None):
    return VegetableCrop.objects.create(
        name=name,
        field_section='Field A',
        planting_date=planting or date.today() - timedelta(days=30),
        expected_harvest_date=harvest or date.today() + timedelta(days=60),
        status=status,
    )


class VegetableCropTest(TestCase):

    def test_create_crop(self):
        crop = make_crop()
        self.assertEqual(crop.name, 'Tomatoes')
        self.assertEqual(crop.status, 'GROWING')

    def test_days_since_planting(self):
        planting = date.today() - timedelta(days=15)
        crop = make_crop(planting=planting)
        self.assertEqual(crop.days_since_planting, 15)

    def test_days_to_harvest(self):
        harvest = date.today() + timedelta(days=30)
        crop = make_crop(harvest=harvest)
        self.assertEqual(crop.days_to_harvest, 30)

    def test_days_to_harvest_none_when_not_set(self):
        crop = VegetableCrop.objects.create(
            name='Onions', field_section='Field B', status='PLANNED',
        )
        self.assertIsNone(crop.days_to_harvest)

    def test_str_representation(self):
        crop = make_crop()
        self.assertIn('Tomatoes', str(crop))
        self.assertIn('Growing', str(crop))

    def test_all_statuses_exist(self):
        expected = {'GROWING', 'HARVESTED', 'FAILED', 'PLANNED'}
        actual = {v for v, _ in CropStatus.choices}
        self.assertEqual(expected, actual)


class CropActivityTest(TestCase):

    def setUp(self):
        self.crop = make_crop()

    def test_create_weeding_activity(self):
        activity = CropActivity.objects.create(
            crop=self.crop,
            activity_type=ActivityType.WEEDING,
            activity_date=date.today(),
            cost_tzs=15000,
            performed_by='Juma',
        )
        self.assertEqual(self.crop.activities.count(), 1)

    def test_create_spraying_activity(self):
        activity = CropActivity.objects.create(
            crop=self.crop,
            activity_type=ActivityType.SPRAYING,
            activity_date=date.today(),
            chemical_name='Dithane M-45',
            chemical_quantity='2 litres',
            cost_tzs=12000,
        )
        self.assertEqual(activity.chemical_name, 'Dithane M-45')

    def test_create_topdressing_activity(self):
        activity = CropActivity.objects.create(
            crop=self.crop,
            activity_type=ActivityType.TOP_DRESSING,
            activity_date=date.today(),
            fertilizer_name='CAN',
            fertilizer_quantity_kg=50,
            cost_tzs=45000,
        )
        self.assertEqual(activity.fertilizer_name, 'CAN')

    def test_str_representation(self):
        activity = CropActivity.objects.create(
            crop=self.crop,
            activity_type=ActivityType.WEEDING,
            activity_date=date.today(),
        )
        self.assertIn('Weeding', str(activity))
        self.assertIn('Tomatoes', str(activity))


class CropInputPurchaseTest(TestCase):

    def setUp(self):
        self.crop = make_crop()

    def test_create_seed_purchase(self):
        purchase = CropInputPurchase.objects.create(
            crop=self.crop,
            input_category='SEEDS',
            item_name='Roma F1 Seeds',
            quantity=5,
            unit='packet',
            unit_cost_tzs=8000,
            purchase_date=date.today(),
        )
        self.assertEqual(purchase.total_cost_tzs, 40000)

    def test_total_cost_calculated_on_save(self):
        purchase = CropInputPurchase.objects.create(
            crop=self.crop,
            input_category='FERTILIZER',
            item_name='DAP',
            quantity=3,
            unit='bag',
            unit_cost_tzs=95000,
            purchase_date=date.today(),
        )
        self.assertEqual(purchase.total_cost_tzs, 285000)

    def test_purchase_without_crop(self):
        purchase = CropInputPurchase.objects.create(
            crop=None,
            input_category='INSECTICIDE',
            item_name='Karate',
            quantity=2,
            unit='litre',
            unit_cost_tzs=15000,
            purchase_date=date.today(),
        )
        self.assertIsNone(purchase.crop)
        self.assertEqual(purchase.total_cost_tzs, 30000)
