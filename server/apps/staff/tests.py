from datetime import date

from django.test import TestCase

from .models import StaffMember, SalaryPayment, Remittance, Department


def make_staff(name='Juma Hassan', dept='POULTRY', salary=350000):
    return StaffMember.objects.create(
        full_name=name,
        department=dept,
        job_title='Worker',
        employment_type='PERMANENT',
        salary_tzs=salary,
        date_joined=date(2023, 1, 1),
        is_active=True,
    )


class StaffMemberTest(TestCase):

    def test_create_staff(self):
        member = make_staff()
        self.assertEqual(member.full_name, 'Juma Hassan')
        self.assertEqual(member.department, 'POULTRY')

    def test_str_representation(self):
        member = make_staff()
        self.assertIn('Juma Hassan', str(member))
        self.assertIn('Poultry', str(member))

    def test_total_paid_zero_initially(self):
        member = make_staff()
        self.assertEqual(member.total_paid_tzs, 0)

    def test_total_paid_accumulates(self):
        member = make_staff()
        SalaryPayment.objects.create(
            staff=member, period_month=1, period_year=2025,
            amount_tzs=350000, payment_date=date.today(), payment_method='CASH',
        )
        SalaryPayment.objects.create(
            staff=member, period_month=2, period_year=2025,
            amount_tzs=350000, payment_date=date.today(), payment_method='CASH',
        )
        self.assertEqual(member.total_paid_tzs, 700000)

    def test_months_employed(self):
        member = StaffMember.objects.create(
            full_name='Test Worker',
            department='MISC',
            salary_tzs=200000,
            date_joined=date(2024, 1, 1),
        )
        self.assertGreater(member.months_employed, 0)

    def test_all_departments_exist(self):
        expected = {'POULTRY', 'SECURITY', 'MANAGEMENT', 'KITCHEN', 'MISC'}
        actual = {v for v, _ in Department.choices}
        self.assertEqual(expected, actual)


class SalaryPaymentTest(TestCase):

    def setUp(self):
        self.member = make_staff()

    def test_create_salary_payment(self):
        payment = SalaryPayment.objects.create(
            staff=self.member,
            period_month=3,
            period_year=2025,
            amount_tzs=350000,
            payment_date=date.today(),
            payment_method='MOBILE',
        )
        self.assertEqual(payment.amount_tzs, 350000)

    def test_unique_together_staff_month_year(self):
        SalaryPayment.objects.create(
            staff=self.member, period_month=4, period_year=2025,
            amount_tzs=350000, payment_date=date.today(),
        )
        with self.assertRaises(Exception):
            SalaryPayment.objects.create(
                staff=self.member, period_month=4, period_year=2025,
                amount_tzs=350000, payment_date=date.today(),
            )

    def test_str_representation(self):
        payment = SalaryPayment.objects.create(
            staff=self.member, period_month=5, period_year=2025,
            amount_tzs=350000, payment_date=date.today(),
        )
        self.assertIn('Juma Hassan', str(payment))
        self.assertIn('350,000', str(payment))


class RemittanceTest(TestCase):

    def test_create_remittance(self):
        rem = Remittance.objects.create(
            remittance_type='ADVANCE',
            recipient_name='Grace Mwenda',
            amount_tzs=50000,
            remittance_date=date.today(),
            payment_method='MOBILE',
            purpose='Emergency advance',
        )
        self.assertEqual(rem.amount_tzs, 50000)

    def test_str_representation(self):
        rem = Remittance.objects.create(
            remittance_type='SUPPLIER',
            recipient_name='Supplier Co.',
            amount_tzs=200000,
            remittance_date=date.today(),
            purpose='Feed payment',
        )
        self.assertIn('Supplier Co.', str(rem))
