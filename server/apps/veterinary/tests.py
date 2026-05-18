from datetime import date, timedelta

from django.test import TestCase

from apps.livestock.models import Animal, AnimalType, AnimalStatus, Gender
from .models import VetVisit, VetVisitAnimal


def make_cow(tag='COW-V01'):
    return Animal.objects.create(
        tag_number=tag,
        animal_type=AnimalType.COW,
        gender=Gender.FEMALE,
        status=AnimalStatus.ALIVE,
        date_of_birth=date.today() - timedelta(days=365),
    )


class VetVisitTest(TestCase):

    def setUp(self):
        self.cow = make_cow()

    def test_create_vet_visit(self):
        visit = VetVisit.objects.create(
            doctor_name='Dr. Kimani',
            visit_date=date.today(),
            reason='Annual checkup',
            total_cost_tzs=150000,
        )
        self.assertEqual(visit.doctor_name, 'Dr. Kimani')
        self.assertEqual(visit.total_cost_tzs, 150000)

    def test_str_representation(self):
        visit = VetVisit.objects.create(
            doctor_name='Dr. Kimani',
            visit_date=date.today(),
            reason='Vaccination campaign',
        )
        self.assertIn('Dr. Kimani', str(visit))

    def test_follow_up_not_due_in_future(self):
        visit = VetVisit.objects.create(
            doctor_name='Dr. Ali',
            visit_date=date.today(),
            reason='Treatment',
            follow_up_required=True,
            follow_up_date=date.today() + timedelta(days=14),
        )
        self.assertFalse(visit.is_follow_up_due)

    def test_follow_up_due_today(self):
        visit = VetVisit.objects.create(
            doctor_name='Dr. Ali',
            visit_date=date.today() - timedelta(days=7),
            reason='Treatment',
            follow_up_required=True,
            follow_up_date=date.today(),
        )
        self.assertTrue(visit.is_follow_up_due)

    def test_follow_up_not_due_when_not_required(self):
        visit = VetVisit.objects.create(
            doctor_name='Dr. Ali',
            visit_date=date.today(),
            reason='Checkup',
            follow_up_required=False,
            follow_up_date=date.today(),
        )
        self.assertFalse(visit.is_follow_up_due)

    def test_add_animal_treatment(self):
        visit = VetVisit.objects.create(
            doctor_name='Dr. Osei',
            visit_date=date.today(),
            reason='Deworming',
        )
        VetVisitAnimal.objects.create(
            vet_visit=visit,
            animal=self.cow,
            condition='Worm burden',
            treatment_given='Albendazole oral drench',
            medication_used='Albendazole',
            dosage='10 ml',
            cost_tzs=5000,
        )
        self.assertEqual(visit.animals_treated.count(), 1)
        self.assertIn(self.cow, visit.animals_treated.all())

    def test_unique_together_visit_animal(self):
        visit = VetVisit.objects.create(
            doctor_name='Dr. Osei',
            visit_date=date.today(),
            reason='Deworming',
        )
        VetVisitAnimal.objects.create(vet_visit=visit, animal=self.cow)
        with self.assertRaises(Exception):
            VetVisitAnimal.objects.create(vet_visit=visit, animal=self.cow)

    def test_multiple_animals_per_visit(self):
        cow2 = make_cow(tag='COW-V02')
        visit = VetVisit.objects.create(
            doctor_name='Dr. Mwangi',
            visit_date=date.today(),
            reason='Vaccination',
        )
        VetVisitAnimal.objects.create(vet_visit=visit, animal=self.cow)
        VetVisitAnimal.objects.create(vet_visit=visit, animal=cow2)
        self.assertEqual(visit.animals_treated.count(), 2)

    def test_treatment_str_representation(self):
        visit = VetVisit.objects.create(
            doctor_name='Dr. Test',
            visit_date=date.today(),
            reason='Test',
        )
        detail = VetVisitAnimal.objects.create(
            vet_visit=visit, animal=self.cow,
        )
        self.assertIn(self.cow.tag_number, str(detail))
