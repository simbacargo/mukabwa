from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase, Client
from django.urls import reverse

from apps.livestock.models import Animal, AnimalType, AnimalStatus, Gender
from .models import MilkProduction, EggProduction, MilkingSession


def make_cow(tag='COW-P01', is_lactating=True, status=AnimalStatus.ALIVE):
    return Animal.objects.create(
        tag_number=tag,
        animal_type=AnimalType.COW,
        gender=Gender.FEMALE,
        status=status,
        is_lactating=is_lactating,
        date_of_birth=date.today() - timedelta(days=730),
    )


def make_flock(tag='CHK-P01', atype=AnimalType.CHICKEN, count=100):
    return Animal.objects.create(
        tag_number=tag,
        animal_type=atype,
        gender=Gender.FEMALE,
        batch_count=count,
        current_count=count,
        status=AnimalStatus.ALIVE,
        date_of_birth=date.today() - timedelta(days=120),
    )


def make_user(username='prod_worker'):
    return User.objects.create_user(username=username, password='pass1234')


# ---------------------------------------------------------------------------
# MilkProduction model
# ---------------------------------------------------------------------------

class MilkProductionModelTest(TestCase):

    def setUp(self):
        self.cow = make_cow()
        self.user = make_user()

    def test_create_milk_record(self):
        record = MilkProduction.objects.create(
            cow=self.cow,
            date=date.today(),
            session=MilkingSession.MORNING,
            liters=Decimal('8.5'),
            recorded_by=self.user,
        )
        self.assertEqual(record.liters, Decimal('8.5'))
        self.assertEqual(record.session, 'AM')

    def test_unique_together_cow_date_session(self):
        MilkProduction.objects.create(
            cow=self.cow,
            date=date.today(),
            session=MilkingSession.MORNING,
            liters=Decimal('8.0'),
        )
        with self.assertRaises(Exception):
            MilkProduction.objects.create(
                cow=self.cow,
                date=date.today(),
                session=MilkingSession.MORNING,
                liters=Decimal('5.0'),
            )

    def test_two_sessions_same_day_allowed(self):
        MilkProduction.objects.create(
            cow=self.cow, date=date.today(), session='AM', liters=8,
        )
        MilkProduction.objects.create(
            cow=self.cow, date=date.today(), session='PM', liters=6,
        )
        self.assertEqual(
            MilkProduction.objects.filter(cow=self.cow, date=date.today()).count(), 2
        )

    def test_rejects_non_cow(self):
        pig = Animal.objects.create(
            tag_number='PIG-M01', animal_type=AnimalType.PIG,
            gender=Gender.FEMALE, status=AnimalStatus.ALIVE,
        )
        with self.assertRaises(ValidationError):
            MilkProduction.objects.create(
                cow=pig, date=date.today(), session='AM', liters=5,
            )

    def test_rejects_male_cow(self):
        bull = Animal.objects.create(
            tag_number='BULL-M01', animal_type=AnimalType.COW,
            gender=Gender.MALE, status=AnimalStatus.ALIVE,
        )
        with self.assertRaises(ValidationError):
            MilkProduction.objects.create(
                cow=bull, date=date.today(), session='AM', liters=5,
            )

    def test_rejects_dead_cow(self):
        dead = make_cow(tag='COW-DEAD', status=AnimalStatus.DEAD)
        with self.assertRaises(ValidationError):
            MilkProduction.objects.create(
                cow=dead, date=date.today(), session='AM', liters=5,
            )

    def test_rejects_zero_liters(self):
        with self.assertRaises(ValidationError):
            MilkProduction.objects.create(
                cow=self.cow, date=date.today(), session='AM', liters=0,
            )

    def test_rejects_negative_liters(self):
        with self.assertRaises(ValidationError):
            MilkProduction.objects.create(
                cow=self.cow, date=date.today(), session='AM', liters=-1,
            )

    def test_manager_today_total(self):
        MilkProduction.objects.create(cow=self.cow, date=date.today(), session='AM', liters=8)
        MilkProduction.objects.create(cow=self.cow, date=date.today(), session='PM', liters=6)
        self.assertEqual(MilkProduction.objects.today_total(), Decimal('14'))

    def test_manager_today_total_excludes_other_dates(self):
        MilkProduction.objects.create(
            cow=self.cow, date=date.today() - timedelta(days=1), session='AM', liters=10,
        )
        self.assertEqual(MilkProduction.objects.today_total(), Decimal('0'))

    def test_str_representation(self):
        record = MilkProduction.objects.create(
            cow=self.cow, date=date.today(), session='AM', liters=8,
        )
        # get_session_display() returns "Morning" not "AM"
        self.assertIn('Morning', str(record))
        self.assertIn('8', str(record))

    def test_multiple_cows_daily_total(self):
        cow2 = make_cow(tag='COW-P02')
        MilkProduction.objects.create(cow=self.cow, date=date.today(), session='AM', liters=10)
        MilkProduction.objects.create(cow=cow2, date=date.today(), session='AM', liters=7)
        self.assertEqual(MilkProduction.objects.today_total(), Decimal('17'))


# ---------------------------------------------------------------------------
# EggProduction model
# ---------------------------------------------------------------------------

class EggProductionModelTest(TestCase):

    def setUp(self):
        self.flock = make_flock()

    def test_create_egg_record(self):
        record = EggProduction.objects.create(
            flock=self.flock,
            date=date.today(),
            eggs_collected=250,
            eggs_broken=5,
        )
        self.assertEqual(record.eggs_collected, 250)
        self.assertEqual(record.net_eggs, 245)

    def test_net_eggs_zero_broken(self):
        record = EggProduction.objects.create(
            flock=self.flock, date=date.today(), eggs_collected=100, eggs_broken=0,
        )
        self.assertEqual(record.net_eggs, 100)

    def test_rejects_broken_exceeding_collected(self):
        with self.assertRaises(ValidationError):
            EggProduction.objects.create(
                flock=self.flock, date=date.today(), eggs_collected=10, eggs_broken=15,
            )

    def test_unique_together_flock_date(self):
        EggProduction.objects.create(
            flock=self.flock, date=date.today(), eggs_collected=100,
        )
        with self.assertRaises(Exception):
            EggProduction.objects.create(
                flock=self.flock, date=date.today(), eggs_collected=80,
            )

    def test_duck_flock_accepted(self):
        duck_flock = make_flock(tag='DUCK-P01', atype=AnimalType.DUCK)
        record = EggProduction.objects.create(
            flock=duck_flock, date=date.today(), eggs_collected=40,
        )
        self.assertEqual(record.eggs_collected, 40)

    def test_rejects_non_poultry_flock(self):
        cow = make_cow(tag='COW-EGG')
        with self.assertRaises(ValidationError):
            EggProduction.objects.create(
                flock=cow, date=date.today(), eggs_collected=10,
            )

    def test_manager_today_total(self):
        flock2 = make_flock(tag='CHK-P02')
        EggProduction.objects.create(flock=self.flock, date=date.today(), eggs_collected=200)
        EggProduction.objects.create(flock=flock2, date=date.today(), eggs_collected=150)
        self.assertEqual(EggProduction.objects.today_total(), 350)

    def test_str_representation(self):
        record = EggProduction.objects.create(
            flock=self.flock, date=date.today(), eggs_collected=100, eggs_broken=2,
        )
        self.assertIn('100', str(record))
        self.assertIn('2', str(record))


# ---------------------------------------------------------------------------
# Milk log views
# ---------------------------------------------------------------------------

class MilkLogViewTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user('milkuser', password='pass1234')
        self.client = Client()
        self.client.login(username='milkuser', password='pass1234')
        self.cow = make_cow(tag='COW-VIEW')

    def test_milk_log_page_renders(self):
        resp = self.client.get(reverse('production:milk_log'))
        self.assertEqual(resp.status_code, 200)

    def test_milk_log_requires_login(self):
        anon = Client()
        resp = anon.get(reverse('production:milk_log'))
        self.assertEqual(resp.status_code, 302)

    def test_milk_log_shows_today_records(self):
        MilkProduction.objects.create(
            cow=self.cow, date=date.today(), session='AM', liters=9,
        )
        resp = self.client.get(reverse('production:milk_log'))
        self.assertContains(resp, self.cow.tag_number)

    def test_htmx_log_milk_post_valid(self):
        resp = self.client.post(
            reverse('production:htmx_log_milk'),
            {
                'cow': self.cow.pk,
                'date': date.today().strftime('%Y-%m-%d'),
                'session': 'AM',
                'liters': '7.5',
            },
            HTTP_HX_REQUEST='true',
        )
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(MilkProduction.objects.filter(cow=self.cow).exists())
        self.assertIn('HX-Trigger', resp.headers)

    def test_htmx_log_milk_post_invalid_returns_422(self):
        resp = self.client.post(
            reverse('production:htmx_log_milk'),
            {'cow': '', 'session': 'AM', 'liters': ''},
            HTTP_HX_REQUEST='true',
        )
        self.assertEqual(resp.status_code, 422)

    def test_htmx_log_milk_duplicate_returns_422(self):
        MilkProduction.objects.create(
            cow=self.cow, date=date.today(), session='AM', liters=8,
        )
        resp = self.client.post(
            reverse('production:htmx_log_milk'),
            {
                'cow': self.cow.pk,
                'date': date.today().strftime('%Y-%m-%d'),
                'session': 'AM',
                'liters': '7.5',
            },
            HTTP_HX_REQUEST='true',
        )
        self.assertEqual(resp.status_code, 422)

    def test_htmx_delete_milk(self):
        record = MilkProduction.objects.create(
            cow=self.cow, date=date.today(), session='PM', liters=6,
        )
        resp = self.client.delete(
            reverse('production:htmx_delete_milk', kwargs={'pk': record.pk}),
            HTTP_HX_REQUEST='true',
        )
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(MilkProduction.objects.filter(pk=record.pk).exists())

    def test_htmx_milk_daily_total(self):
        MilkProduction.objects.create(
            cow=self.cow, date=date.today(), session='AM', liters=8,
        )
        resp = self.client.get(
            reverse('production:htmx_milk_daily_total') + f'?date={date.today()}',
            HTTP_HX_REQUEST='true',
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, '8')
