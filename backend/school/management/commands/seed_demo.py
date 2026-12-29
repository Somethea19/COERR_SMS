# Adds made-up students for practice: manage.py seed_demo
# It stops if the database already has students or intakes. Do not use it in the real database.

from datetime import date, time, timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from school.models import Building, Enrollment, Fee, Intake, Level, Payment, SchoolClass, Student, StudentKind, Teacher


class Command(BaseCommand):
    help = 'Fill an empty database with made-up fees, intakes, students, teachers and classes, for trying the system.'

    @transaction.atomic
    def handle(self, *args, **options):
        if Intake.objects.exists() or Student.objects.exists():
            raise CommandError('The database already has intakes or students. Demo data was not added.')
        staff = get_user_model().objects.filter(is_staff=True).first()
        if not staff:
            raise CommandError('Create a staff account first: python manage.py createsuperuser')

        levels = list(Level.objects.all()[:6])
        buildings = list(Building.objects.all())
        for i, building in enumerate(buildings):
            for kind, tuition in ((StudentKind.NEW, 40 + 5 * i), (StudentKind.OLD, 35 + 5 * i)):
                Fee.objects.get_or_create(building=building, kind=kind, defaults={'tuition': tuition, 'book': 5})

        today = timezone.localdate()
        month = today.year * 12 + today.month - 1 - 6
        last_opens = date(month // 12, month % 12 + 1, 1)
        last = Intake.objects.create(
            name='Demo: last intake', registration_opens=last_opens,
            registration_closes=last_opens + timedelta(days=14), test_date=last_opens + timedelta(days=17),
            new_payment_date=last_opens + timedelta(days=21), old_payment_date=last_opens + timedelta(days=20))
        now = Intake.objects.create(
            name='Demo: this intake', registration_opens=today.replace(day=1),
            registration_closes=today + timedelta(days=7), test_date=today + timedelta(days=10),
            new_payment_date=today + timedelta(days=15), old_payment_date=today + timedelta(days=14))

        def student(name, gender, n):
            return Student.objects.create(full_name=name, gender=gender, phone=f'0120000{n:02d}',
                                          date_of_birth=date(2008, n % 12 + 1, 10))

        old = [('Demo Sokha', 'F'), ('Demo Dara', 'M'), ('Demo Bopha', 'F'), ('Demo Vuthy', 'M')]
        new = [('Demo Chanthy', 'F'), ('Demo Rith', 'M'), ('Demo Sreymom', 'F'), ('Demo Piseth', 'M'),
               ('Demo Kunthea', 'F')]
        for n, (name, gender) in enumerate(old):
            building = buildings[n % len(buildings)]
            enrollment = Enrollment.objects.create(student=student(name, gender, n), intake=last, building=building,
                                                   kind=StudentKind.NEW, level=levels[n % 3], test_score=50 + n)
            fee = Fee.objects.get(building=building, kind=StudentKind.NEW)
            Payment.objects.create(enrollment=enrollment, tuition=fee.tuition, book=fee.book, received_by=staff)
        for n, (name, gender) in enumerate(new, start=len(old)):
            Enrollment.objects.create(student=student(name, gender, n), intake=now, kind=StudentKind.NEW,
                                      building=buildings[n % len(buildings)],
                                      level=levels[1] if n >= 7 else None)
        for n, name in enumerate(('Demo Teacher Sophea', 'Demo Teacher Narin')):
            teacher = Teacher.objects.create(full_name=name, phone=f'0110000{n:02d}')
            for i, building in enumerate(buildings):
                SchoolClass.objects.create(intake=now, building=building, level=levels[n], teacher=teacher,
                                           days=SchoolClass.Days.WEEKDAY, start_time=time(11 + 2 * i + n))
        self.stdout.write(self.style.SUCCESS('Demo data added.'))
