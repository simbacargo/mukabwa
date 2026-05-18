from datetime import date

from django.test import TestCase

from .models import Expense, GeneralPurchase, ExpenseCategory


class ExpenseModelTest(TestCase):

    def test_create_expense(self):
        exp = Expense.objects.create(
            category=ExpenseCategory.VETERINARY,
            description='Deworming all cattle',
            amount_tzs=85000,
            expense_date=date.today(),
            payment_method='CASH',
        )
        self.assertEqual(exp.amount_tzs, 85000)
        self.assertEqual(exp.category, 'VET')

    def test_str_representation(self):
        exp = Expense.objects.create(
            category='TRANSPORT',
            description='Market run',
            amount_tzs=30000,
            expense_date=date.today(),
        )
        self.assertIn('Transport', str(exp))
        self.assertIn('30,000', str(exp))  # amount formatted with intcomma in __str__

    def test_all_categories_exist(self):
        expected = {'SALARY', 'VET', 'FEED', 'SEEDS', 'TRANSPORT',
                    'UTILITIES', 'EQUIPMENT', 'REPAIRS', 'MARKETING', 'MISC'}
        actual = {v for v, _ in ExpenseCategory.choices}
        self.assertEqual(expected, actual)


class GeneralPurchaseModelTest(TestCase):

    def test_total_cost_calculated(self):
        purchase = GeneralPurchase.objects.create(
            category='EQUIPMENT',
            item_name='Wheelbarrow',
            quantity=2,
            unit='unit',
            unit_cost_tzs=75000,
            purchase_date=date.today(),
        )
        self.assertEqual(purchase.total_cost_tzs, 150000)

    def test_str_representation(self):
        purchase = GeneralPurchase.objects.create(
            category='SUPPLIES',
            item_name='Ear tags',
            quantity=100,
            unit='pcs',
            unit_cost_tzs=500,
            purchase_date=date.today(),
        )
        self.assertIn('Ear tags', str(purchase))
