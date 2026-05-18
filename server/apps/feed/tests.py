from datetime import date
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase

from .models import FeedStock, FeedPurchase, FeedConsumptionLog, FeedCategory, FeedUnit


def make_stock(category='DAIRY', qty=500, reorder=100):
    return FeedStock.objects.create(
        category=category,
        feed_name='Test Feed',
        unit=FeedUnit.KG,
        quantity_on_hand=qty,
        reorder_level=reorder,
    )


class FeedStockTest(TestCase):

    def test_is_low_when_at_reorder_level(self):
        stock = make_stock(qty=100, reorder=100)
        self.assertTrue(stock.is_low)

    def test_is_low_when_below_reorder_level(self):
        stock = make_stock(qty=50, reorder=100)
        self.assertTrue(stock.is_low)

    def test_not_low_when_above_reorder_level(self):
        stock = make_stock(qty=200, reorder=100)
        self.assertFalse(stock.is_low)

    def test_status_label_low(self):
        stock = make_stock(qty=50, reorder=100)
        self.assertEqual(stock.status_label, 'Low Stock')

    def test_status_label_ok(self):
        stock = make_stock(qty=500, reorder=100)
        self.assertEqual(stock.status_label, 'OK')

    def test_str_representation(self):
        stock = make_stock()
        self.assertIn('DAIRY', str(stock).upper())


class FeedPurchaseTest(TestCase):

    def setUp(self):
        self.stock = make_stock(qty=0)

    def test_purchase_calculates_total(self):
        purchase = FeedPurchase.objects.create(
            category='DAIRY',
            feed_name='Dairy Meal',
            quantity=Decimal('50'),
            unit=FeedUnit.KG,
            cost_per_unit_tzs=2000,
            purchase_date=date.today(),
        )
        self.assertEqual(purchase.total_cost_tzs, 100000)

    def test_purchase_increments_stock(self):
        initial = FeedStock.objects.get(category='DAIRY').quantity_on_hand
        FeedPurchase.objects.create(
            category='DAIRY',
            feed_name='Dairy Meal',
            quantity=Decimal('100'),
            unit=FeedUnit.KG,
            cost_per_unit_tzs=1800,
            purchase_date=date.today(),
        )
        updated = FeedStock.objects.get(category='DAIRY').quantity_on_hand
        self.assertEqual(updated, initial + 100)

    def test_purchase_creates_new_stock_if_not_exists(self):
        FeedStock.objects.filter(category='PIG').delete()
        FeedPurchase.objects.create(
            category='PIG',
            feed_name='Pig Grower',
            quantity=Decimal('80'),
            unit=FeedUnit.KG,
            cost_per_unit_tzs=1500,
            purchase_date=date.today(),
        )
        self.assertTrue(FeedStock.objects.filter(category='PIG').exists())

    def test_str_representation(self):
        purchase = FeedPurchase.objects.create(
            category='DAIRY',
            feed_name='Dairy Meal',
            quantity=50,
            unit=FeedUnit.KG,
            cost_per_unit_tzs=2000,
            purchase_date=date.today(),
        )
        self.assertIn('DAIRY', str(purchase).upper())


class FeedConsumptionLogTest(TestCase):

    def setUp(self):
        self.stock = make_stock(qty=300)

    def test_consumption_reduces_stock(self):
        FeedConsumptionLog.objects.create(
            category='DAIRY',
            date=date.today(),
            quantity_used=Decimal('50'),
            unit=FeedUnit.KG,
        )
        updated = FeedStock.objects.get(category='DAIRY').quantity_on_hand
        self.assertEqual(updated, Decimal('250'))

    def test_rejects_consumption_exceeding_stock(self):
        with self.assertRaises(ValidationError):
            FeedConsumptionLog.objects.create(
                category='DAIRY',
                date=date.today(),
                quantity_used=Decimal('9999'),
                unit=FeedUnit.KG,
            )

    def test_rejects_consumption_when_no_stock_record(self):
        FeedStock.objects.filter(category='BULL').delete()
        with self.assertRaises(ValidationError):
            FeedConsumptionLog.objects.create(
                category='BULL',
                date=date.today(),
                quantity_used=Decimal('10'),
                unit=FeedUnit.KG,
            )

    def test_str_representation(self):
        log = FeedConsumptionLog.objects.create(
            category='DAIRY',
            date=date.today(),
            quantity_used=Decimal('20'),
            unit=FeedUnit.KG,
        )
        self.assertIn('DAIRY', str(log).upper())
