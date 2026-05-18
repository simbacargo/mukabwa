from datetime import date

from django.test import TestCase

from .models import Sale, SaleItem, ProductType, PaymentMethod


class SaleModelTest(TestCase):

    def _make_sale(self, **kwargs):
        defaults = {
            'sale_date': date.today(),
            'buyer_name': 'Test Buyer',
            'payment_method': PaymentMethod.CASH,
        }
        defaults.update(kwargs)
        return Sale.objects.create(**defaults)

    def test_create_sale(self):
        sale = self._make_sale()
        self.assertEqual(sale.total_amount_tzs, 0)

    def test_total_calculated_from_items(self):
        sale = self._make_sale()
        SaleItem.objects.create(
            sale=sale,
            product_type=ProductType.MILK,
            quantity=20,
            unit='litres',
            unit_price_tzs=1200,
        )
        sale.refresh_from_db()
        self.assertEqual(sale.total_amount_tzs, 24000)

    def test_total_accumulates_multiple_items(self):
        sale = self._make_sale()
        SaleItem.objects.create(
            sale=sale, product_type='MILK', quantity=10,
            unit='litres', unit_price_tzs=1200,
        )
        SaleItem.objects.create(
            sale=sale, product_type='EGGS', quantity=5,
            unit='trays', unit_price_tzs=7000,
        )
        sale.refresh_from_db()
        self.assertEqual(sale.total_amount_tzs, 12000 + 35000)

    def test_balance_due_when_partial_payment(self):
        sale = self._make_sale(amount_received_tzs=10000)
        SaleItem.objects.create(
            sale=sale, product_type='MILK', quantity=20,
            unit='litres', unit_price_tzs=1200,
        )
        sale.refresh_from_db()
        self.assertEqual(sale.balance_due_tzs, 14000)

    def test_is_paid_true_when_fully_paid(self):
        sale = self._make_sale()
        SaleItem.objects.create(
            sale=sale, product_type='MILK', quantity=10,
            unit='litres', unit_price_tzs=1000,
        )
        sale.refresh_from_db()
        sale.amount_received_tzs = 10000
        sale.save()
        self.assertTrue(sale.is_paid)

    def test_is_paid_false_when_unpaid(self):
        sale = self._make_sale()
        SaleItem.objects.create(
            sale=sale, product_type='MILK', quantity=10,
            unit='litres', unit_price_tzs=1000,
        )
        self.assertFalse(sale.is_paid)

    def test_sale_item_line_total_calculated(self):
        sale = self._make_sale()
        item = SaleItem.objects.create(
            sale=sale, product_type='VEGETABLES', quantity=5,
            unit='kg', unit_price_tzs=3000,
        )
        self.assertEqual(item.line_total_tzs, 15000)

    def test_str_representation(self):
        sale = self._make_sale()
        self.assertIn('Sale', str(sale))

    def test_sale_item_str_representation(self):
        sale = self._make_sale()
        item = SaleItem.objects.create(
            sale=sale, product_type='MILK', quantity=10,
            unit='litres', unit_price_tzs=1200,
        )
        self.assertIn('Milk', str(item))


class SaleViewTest(TestCase):

    def setUp(self):
        from django.contrib.auth.models import User
        from django.test import Client
        self.user = User.objects.create_user('saleuser', password='pass1234')
        self.client = Client()
        self.client.login(username='saleuser', password='pass1234')

    def test_sale_list_renders(self):
        from django.urls import reverse
        resp = self.client.get(reverse('sales:sale_list'))
        self.assertEqual(resp.status_code, 200)

    def test_sale_create_get(self):
        from django.urls import reverse
        resp = self.client.get(reverse('sales:sale_create'))
        self.assertEqual(resp.status_code, 200)

    def test_sale_create_post(self):
        from django.urls import reverse
        resp = self.client.post(reverse('sales:sale_create'), {
            'sale_date': date.today().strftime('%Y-%m-%d'),
            'buyer_name': 'Mzee Shamba',
            'payment_method': 'CASH',
            'amount_received_tzs': 0,
        })
        self.assertEqual(Sale.objects.count(), 1)
