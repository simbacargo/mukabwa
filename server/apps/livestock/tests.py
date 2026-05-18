from datetime import date, timedelta

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase, Client
from django.urls import reverse

from .models import (
    Animal, AnimalType, AnimalStatus, Gender,
    LifecycleEvent, VaccinationRecord, MedicationRecord,
)


def make_cow(tag='COW-T01', name='Testi', gender=Gender.FEMALE,
             dob=None, status=AnimalStatus.ALIVE, **kwargs):
    return Animal.objects.create(
        tag_number=tag,
        animal_type=AnimalType.COW,
        name=name,
        gender=gender,
        date_of_birth=dob or date.today() - timedelta(days=60),
        status=status,
        **kwargs,
    )


def make_user(username='worker'):
    return User.objects.create_user(username=username, password='pass1234')


# ---------------------------------------------------------------------------
# Animal model
# ---------------------------------------------------------------------------

class AnimalModelTest(TestCase):

    def test_create_individual_cow(self):
        cow = make_cow()
        self.assertEqual(cow.animal_type, AnimalType.COW)
        self.assertEqual(cow.tracking_type, 'INDIVIDUAL')

    def test_batch_tracking_set_for_chicken(self):
        flock = Animal.objects.create(
            tag_number='CHK-01',
            animal_type=AnimalType.CHICKEN,
            gender=Gender.FEMALE,
            batch_count=100,
            current_count=100,
            status=AnimalStatus.ALIVE,
        )
        self.assertEqual(flock.tracking_type, 'BATCH')

    def test_batch_tracking_set_for_duck(self):
        duck = Animal.objects.create(
            tag_number='DUCK-01',
            animal_type=AnimalType.DUCK,
            gender=Gender.FEMALE,
            batch_count=50,
            current_count=50,
            status=AnimalStatus.ALIVE,
        )
        self.assertEqual(duck.tracking_type, 'BATCH')

    def test_age_days_calculated_correctly(self):
        dob = date.today() - timedelta(days=30)
        cow = make_cow(tag='COW-AGE', dob=dob)
        self.assertEqual(cow.age_days, 30)

    def test_age_days_none_when_no_dob(self):
        cow = Animal.objects.create(
            tag_number='COW-NODOB',
            animal_type=AnimalType.COW,
            gender=Gender.FEMALE,
            status=AnimalStatus.ALIVE,
        )
        self.assertIsNone(cow.age_days)

    def test_age_display_days(self):
        cow = make_cow(tag='COW-D1', dob=date.today() - timedelta(days=10))
        self.assertIn('day', cow.age_display)

    def test_age_display_months(self):
        cow = make_cow(tag='COW-M1', dob=date.today() - timedelta(days=90))
        self.assertIn('month', cow.age_display)

    def test_tag_number_unique(self):
        make_cow(tag='COW-UNIQ')
        with self.assertRaises(Exception):
            make_cow(tag='COW-UNIQ')

    def test_sire_must_be_male(self):
        female = make_cow(tag='COW-F1', gender=Gender.FEMALE)
        with self.assertRaises(ValidationError):
            Animal.objects.create(
                tag_number='COW-SON',
                animal_type=AnimalType.COW,
                gender=Gender.MALE,
                status=AnimalStatus.ALIVE,
                sire=female,
            )

    def test_dam_must_be_female(self):
        male = make_cow(tag='COW-M2', gender=Gender.MALE)
        with self.assertRaises(ValidationError):
            Animal.objects.create(
                tag_number='COW-KID',
                animal_type=AnimalType.COW,
                gender=Gender.FEMALE,
                status=AnimalStatus.ALIVE,
                dam=male,
            )

    def test_sire_must_be_same_type(self):
        pig = Animal.objects.create(
            tag_number='PIG-S1',
            animal_type=AnimalType.PIG,
            gender=Gender.MALE,
            status=AnimalStatus.ALIVE,
        )
        with self.assertRaises(ValidationError):
            Animal.objects.create(
                tag_number='COW-KID2',
                animal_type=AnimalType.COW,
                gender=Gender.FEMALE,
                status=AnimalStatus.ALIVE,
                sire=pig,
            )

    def test_lactating_only_for_female_cows(self):
        with self.assertRaises(ValidationError):
            Animal.objects.create(
                tag_number='COW-LAC',
                animal_type=AnimalType.COW,
                gender=Gender.MALE,
                status=AnimalStatus.ALIVE,
                is_lactating=True,
            )

    def test_str_representation(self):
        cow = make_cow(tag='COW-STR', name='Bella')
        self.assertIn('Cow', str(cow))   # get_animal_type_display() returns "Cow" not "COW"
        self.assertIn('Bella', str(cow))


# ---------------------------------------------------------------------------
# 21-day ear-tag logic
# ---------------------------------------------------------------------------

class EarTagTest(TestCase):

    def test_ear_tag_due_date_is_21_days_after_birth(self):
        dob = date.today() - timedelta(days=10)
        cow = make_cow(tag='COW-ET1', dob=dob)
        self.assertEqual(cow.ear_tag_due_date, dob + timedelta(days=21))

    def test_needs_ear_tagging_true_on_day_21(self):
        dob = date.today() - timedelta(days=21)
        cow = make_cow(tag='COW-ET2', dob=dob)
        self.assertTrue(cow.needs_ear_tagging)

    def test_needs_ear_tagging_false_on_day_20(self):
        dob = date.today() - timedelta(days=20)
        cow = make_cow(tag='COW-ET3', dob=dob)
        self.assertFalse(cow.needs_ear_tagging)

    def test_needs_ear_tagging_false_on_day_22(self):
        dob = date.today() - timedelta(days=22)
        cow = make_cow(tag='COW-ET4', dob=dob)
        self.assertFalse(cow.needs_ear_tagging)

    def test_ear_tag_overdue_between_day_22_and_60(self):
        dob = date.today() - timedelta(days=40)
        cow = make_cow(tag='COW-ET5', dob=dob)
        self.assertTrue(cow.ear_tag_overdue)

    def test_ear_tag_not_overdue_before_day_21(self):
        dob = date.today() - timedelta(days=15)
        cow = make_cow(tag='COW-ET6', dob=dob)
        self.assertFalse(cow.ear_tag_overdue)

    def test_ear_tag_not_overdue_after_day_60(self):
        dob = date.today() - timedelta(days=65)
        cow = make_cow(tag='COW-ET7', dob=dob)
        self.assertFalse(cow.ear_tag_overdue)

    def test_ear_tag_no_due_date_for_non_cow(self):
        pig = Animal.objects.create(
            tag_number='PIG-ET1',
            animal_type=AnimalType.PIG,
            gender=Gender.FEMALE,
            date_of_birth=date.today() - timedelta(days=21),
            status=AnimalStatus.ALIVE,
        )
        self.assertIsNone(pig.ear_tag_due_date)

    def test_ear_tag_days_remaining(self):
        dob = date.today() - timedelta(days=14)
        cow = make_cow(tag='COW-ET8', dob=dob)
        self.assertEqual(cow.ear_tag_days_remaining, 7)

    def test_manager_ear_tag_due_today(self):
        dob_today = date.today() - timedelta(days=21)
        dob_other = date.today() - timedelta(days=10)
        cow_due = make_cow(tag='COW-DUE', dob=dob_today)
        make_cow(tag='COW-NOT', dob=dob_other)
        due = Animal.objects.ear_tag_due_today()
        self.assertIn(cow_due, due)
        self.assertEqual(due.count(), 1)

    def test_manager_ear_tag_overdue(self):
        dob_overdue = date.today() - timedelta(days=35)
        dob_ok = date.today() - timedelta(days=10)
        cow_od = make_cow(tag='COW-OD', dob=dob_overdue)
        make_cow(tag='COW-OK', dob=dob_ok)
        overdue = Animal.objects.ear_tag_overdue()
        self.assertIn(cow_od, overdue)

    def test_dead_cow_excluded_from_ear_tag_due(self):
        dob = date.today() - timedelta(days=21)
        dead = make_cow(tag='COW-DD', dob=dob, status=AnimalStatus.DEAD)
        due = Animal.objects.ear_tag_due_today()
        self.assertNotIn(dead, due)

    def test_manager_ear_tag_upcoming(self):
        dob = date.today() - timedelta(days=17)  # due in 4 days
        cow = make_cow(tag='COW-UP', dob=dob)
        upcoming = Animal.objects.ear_tag_upcoming(days_ahead=7)
        self.assertIn(cow, upcoming)


# ---------------------------------------------------------------------------
# Lifecycle events
# ---------------------------------------------------------------------------

class LifecycleEventTest(TestCase):

    def setUp(self):
        self.user = make_user()
        self.cow = make_cow()

    def test_death_event_updates_animal_status(self):
        LifecycleEvent.objects.create(
            animal=self.cow,
            event_type=LifecycleEvent.EventType.DEATH,
            event_date=date.today(),
            cause_of_death='Disease',
            recorded_by=self.user,
        )
        self.cow.refresh_from_db()
        self.assertEqual(self.cow.status, AnimalStatus.DEAD)

    def test_sale_event_updates_animal_status(self):
        LifecycleEvent.objects.create(
            animal=self.cow,
            event_type=LifecycleEvent.EventType.SALE,
            event_date=date.today(),
            amount_tzs=1500000,
            buyer_name='John Doe',
        )
        self.cow.refresh_from_db()
        self.assertEqual(self.cow.status, AnimalStatus.SOLD)

    def test_transfer_event_updates_location(self):
        LifecycleEvent.objects.create(
            animal=self.cow,
            event_type=LifecycleEvent.EventType.TRANSFER,
            event_date=date.today(),
            to_location='Field B Paddock',
        )
        self.cow.refresh_from_db()
        self.assertEqual(self.cow.location, 'Field B Paddock')

    def test_str_representation(self):
        event = LifecycleEvent.objects.create(
            animal=self.cow,
            event_type=LifecycleEvent.EventType.BIRTH,
            event_date=date.today(),
        )
        self.assertIn('BIRTH', str(event).upper())

    def test_alive_event_does_not_change_status(self):
        LifecycleEvent.objects.create(
            animal=self.cow,
            event_type=LifecycleEvent.EventType.WEIGHT_CHECK,
            event_date=date.today(),
            weight_kg=320,
        )
        self.cow.refresh_from_db()
        self.assertEqual(self.cow.status, AnimalStatus.ALIVE)


# ---------------------------------------------------------------------------
# Vaccination & Medication
# ---------------------------------------------------------------------------

class VaccinationTest(TestCase):

    def setUp(self):
        self.cow = make_cow()

    def test_create_vaccination(self):
        vacc = VaccinationRecord.objects.create(
            animal=self.cow,
            vaccine_name='FMD Vaccine',
            date_administered=date.today(),
            cost_tzs=25000,
        )
        self.assertEqual(self.cow.vaccinations.count(), 1)
        self.assertEqual(vacc.vaccine_name, 'FMD Vaccine')

    def test_str_representation(self):
        vacc = VaccinationRecord.objects.create(
            animal=self.cow,
            vaccine_name='Anthrax',
            date_administered=date.today(),
        )
        self.assertIn('Anthrax', str(vacc))


class MedicationTest(TestCase):

    def setUp(self):
        self.cow = make_cow()

    def test_create_medication(self):
        med = MedicationRecord.objects.create(
            animal=self.cow,
            medication_name='Oxytetracycline',
            date_administered=date.today(),
            dosage='10 ml',
            duration_days=5,
            cost_tzs=8000,
        )
        self.assertEqual(self.cow.medications.count(), 1)

    def test_withdrawal_end_date(self):
        med = MedicationRecord.objects.create(
            animal=self.cow,
            medication_name='Test Drug',
            date_administered=date.today(),
            withdrawal_period_days=7,
        )
        self.assertEqual(med.withdrawal_end_date, date.today() + timedelta(days=7))

    def test_in_withdrawal_true_during_period(self):
        med = MedicationRecord.objects.create(
            animal=self.cow,
            medication_name='Test Drug',
            date_administered=date.today(),
            withdrawal_period_days=5,
        )
        self.assertTrue(med.in_withdrawal)

    def test_in_withdrawal_false_no_period(self):
        med = MedicationRecord.objects.create(
            animal=self.cow,
            medication_name='Safe Drug',
            date_administered=date.today(),
            withdrawal_period_days=0,
        )
        self.assertFalse(med.in_withdrawal)


# ---------------------------------------------------------------------------
# Views — livestock list & detail
# ---------------------------------------------------------------------------

class LivestockViewTest(TestCase):

    def setUp(self):
        self.user = make_user('viewuser')
        self.client = Client()
        self.client.login(username='viewuser', password='pass1234')
        self.cow = make_cow()

    def test_animal_list_requires_login(self):
        anon = Client()
        resp = anon.get(reverse('livestock:animal_list'))
        self.assertRedirects(resp, '/auth/login/?next=/livestock/')

    def test_animal_list_renders(self):
        resp = self.client.get(reverse('livestock:animal_list'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, self.cow.tag_number)

    def test_animal_list_filter_by_type(self):
        resp = self.client.get(reverse('livestock:animal_list') + '?type=COW')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, self.cow.tag_number)

    def test_animal_list_filter_excludes_wrong_type(self):
        resp = self.client.get(reverse('livestock:animal_list') + '?type=PIG')
        self.assertNotContains(resp, self.cow.tag_number)

    def test_animal_detail_renders(self):
        resp = self.client.get(reverse('livestock:animal_detail', kwargs={'pk': self.cow.pk}))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, self.cow.tag_number)

    def test_animal_detail_404_for_unknown(self):
        resp = self.client.get(reverse('livestock:animal_detail', kwargs={'pk': 999999}))
        self.assertEqual(resp.status_code, 404)

    def test_animal_create_get(self):
        resp = self.client.get(reverse('livestock:animal_create'))
        self.assertEqual(resp.status_code, 200)

    def test_animal_create_post_valid(self):
        resp = self.client.post(reverse('livestock:animal_create'), {
            'tag_number': 'COW-NEW',
            'animal_type': 'COW',
            'gender': 'F',
            'status': 'ALIVE',
            'purchase_price': 0,
            'batch_count': 1,
            'current_count': 1,
        })
        self.assertEqual(Animal.objects.filter(tag_number='COW-NEW').count(), 1)

    def test_animal_create_post_duplicate_tag(self):
        resp = self.client.post(reverse('livestock:animal_create'), {
            'tag_number': self.cow.tag_number,
            'animal_type': 'COW',
            'gender': 'F',
        })
        # Should not redirect (form invalid)
        self.assertEqual(resp.status_code, 200)


# ---------------------------------------------------------------------------
# HTMX views
# ---------------------------------------------------------------------------

class HtmxLivestockTest(TestCase):

    def setUp(self):
        self.user = make_user('htmxuser')
        self.client = Client()
        self.client.login(username='htmxuser', password='pass1234')

    def test_htmx_quick_birth_get(self):
        resp = self.client.get(
            reverse('livestock:htmx_quick_birth'),
            HTTP_HX_REQUEST='true',
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'form')

    def test_htmx_quick_birth_post_valid(self):
        resp = self.client.post(
            reverse('livestock:htmx_quick_birth'),
            {
                'tag_number': 'COW-BIRTH',
                'animal_type': 'COW',
                'gender': 'F',
                'date_of_birth': date.today().strftime('%Y-%m-%d'),
            },
            HTTP_HX_REQUEST='true',
        )
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(Animal.objects.filter(tag_number='COW-BIRTH').exists())
        self.assertIn('HX-Trigger', resp.headers)
        self.assertIn('livestockChanged', resp.headers['HX-Trigger'])

    def test_htmx_quick_birth_post_invalid(self):
        resp = self.client.post(
            reverse('livestock:htmx_quick_birth'),
            {'tag_number': ''},  # missing required fields
            HTTP_HX_REQUEST='true',
        )
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(Animal.objects.filter(tag_number='').exists())

    def test_htmx_log_mortality_get(self):
        resp = self.client.get(
            reverse('livestock:htmx_log_mortality'),
            HTTP_HX_REQUEST='true',
        )
        self.assertEqual(resp.status_code, 200)

    def test_htmx_log_mortality_post_valid(self):
        cow = make_cow(tag='COW-MORT')
        resp = self.client.post(
            reverse('livestock:htmx_log_mortality'),
            {
                'animal': cow.pk,
                'event_date': date.today().strftime('%Y-%m-%d'),
                'cause_of_death': 'Pneumonia',
                'value_loss_tzs': 900000,
            },
            HTTP_HX_REQUEST='true',
        )
        self.assertEqual(resp.status_code, 200)
        cow.refresh_from_db()
        self.assertEqual(cow.status, AnimalStatus.DEAD)

    def test_htmx_ear_tag_alerts(self):
        dob = date.today() - timedelta(days=21)
        make_cow(tag='COW-ETA', dob=dob)
        resp = self.client.get(
            reverse('livestock:htmx_ear_tag_alerts'),
            HTTP_HX_REQUEST='true',
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'COW-ETA')

    def test_htmx_livestock_stats(self):
        make_cow(tag='COW-STAT')
        resp = self.client.get(
            reverse('livestock:htmx_livestock_stats'),
            HTTP_HX_REQUEST='true',
        )
        self.assertEqual(resp.status_code, 200)
