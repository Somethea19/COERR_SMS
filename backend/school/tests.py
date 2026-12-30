# TESTS: check that the school's rules still work. They use their own empty database, never the real one.
# Run them after every change, in backend/:
#     .venv\Scripts\python manage.py test
# If you change a rule on purpose, change its test here too.

from datetime import time, timedelta

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.management import call_command
from django.utils import timezone
from rest_framework.test import APIClient, APITestCase

from .models import Building, Enrollment, Fee, Intake, Level, Payment, SchoolClass, Student, Teacher


class SchoolTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = get_user_model().objects.create_user('office', password='pw-office-1', is_staff=True)
        cls.today = timezone.localdate()
        cls.building, cls.other_building = Building.objects.all()[:2]
        cls.level = Level.objects.create(name='Level 1', order=1)
        Fee.objects.create(building=cls.building, kind='new', tuition=40, book=5)
        Fee.objects.create(building=cls.building, kind='old', tuition=30, book=5)
        cls.last = cls.make_intake('Last', 200)
        cls.now = cls.make_intake('Now', 1)

    @classmethod
    def make_intake(cls, name, days_ago, length=5):
        opens = cls.today - timedelta(days=days_ago)
        return Intake.objects.create(name=name, registration_opens=opens,
                                     registration_closes=opens + timedelta(days=length))

    def setUp(self):
        cache.clear()  # resets the rate limits
        self.public = APIClient()
        self.client.force_authenticate(self.staff)
        self.form = {'full_name': 'Sok  Dara', 'gender': 'M', 'date_of_birth': '2008-05-01',
                     'phone': '012 345 678', 'building': self.building.pk}

    def register(self, **changes):
        return self.client.post('/api/register/', {'intake': self.now.pk, **self.form, **changes}, format='json')

    def enroll(self, intake, kind='new', level=True, paid=False, name='Student'):
        student = Student.objects.create(full_name=name, gender='F', date_of_birth='2008-01-01', phone='012000000')
        enrollment = Enrollment.objects.create(student=student, intake=intake, kind=kind, building=self.building,
                                               level=self.level if level else None)
        if paid:
            Payment.objects.create(enrollment=enrollment, tuition=40, book=5, received_by=self.staff)
        return enrollment

    def pay(self, enrollment, total):
        return self.client.post(f'/api/enrollments/{enrollment.pk}/pay/', {'total': total}, format='json')

    def test_three_buildings_exist(self):
        self.assertEqual([b.name for b in Building.objects.all()], ['C1', 'C2', 'C3'])
        names = list(Level.objects.exclude(pk=self.level.pk).values_list('name', flat=True))
        self.assertEqual((len(names), names[:4], names[-6:]), (
            21, ['Pre0', 'Pre1A', '1A', '1B'], ['7B', '8', '9', '10', '11', '12']))

    def test_register_creates_new_student_waiting_for_test(self):
        response = self.register()
        self.assertEqual(response.status_code, 201, response.data)
        enrollment = Enrollment.objects.get()
        self.assertEqual((enrollment.intake, enrollment.kind, enrollment.stage), (self.now, 'new', 'waiting_test'))
        self.assertEqual((enrollment.student.full_name, enrollment.student.phone), ('Sok Dara', '012345678'))

    def test_register_refused_when_closed(self):
        Intake.objects.filter(pk=self.now.pk).update(registration_closes=self.today - timedelta(days=1))
        self.assertEqual(self.register().status_code, 400)
        self.assertEqual(Student.objects.count(), 0)

    def test_register_twice_is_refused(self):
        self.register()
        self.assertEqual(self.register().status_code, 400)
        self.assertEqual(Student.objects.count(), 1)

    def test_unpaid_student_can_register_again_later_but_paid_cannot(self):
        self.register()
        Enrollment.objects.update(intake=self.last)
        self.assertEqual(self.register().status_code, 201)
        self.assertEqual(Student.objects.count(), 1)
        Enrollment.objects.filter(intake=self.now).delete()
        Payment.objects.create(enrollment=Enrollment.objects.get(), tuition=1, book=0, received_by=self.staff)
        self.assertEqual(self.register().status_code, 400)

    def test_register_validates_input(self):
        for change in ({'phone': 'abc'}, {'date_of_birth': str(self.today)}, {'full_name': ' '}, {'building': 999}):
            self.assertEqual(self.register(**change).status_code, 400, change)

    def test_intakes_must_be_six_months_apart(self):
        def create(months):
            total = self.now.registration_opens.year * 12 + self.now.registration_opens.month - 1 + months
            opens = f'{total // 12}-{total % 12 + 1:02d}-01'
            return self.client.post('/api/intakes/', {'name': f'In {months}', 'registration_opens': opens,
                                                      'registration_closes': opens}, format='json')
        self.assertIn('registration_opens', create(5).data)
        self.assertEqual(create(6).status_code, 201)

    def test_intake_dates_must_be_in_order(self):
        url = f'/api/intakes/{self.now.pk}/'
        day = lambda n: str(self.now.registration_closes + timedelta(days=n))
        self.assertIn('test_date', self.client.patch(url, {'test_date': day(-1)}).data)
        self.assertIn('new_payment_date', self.client.patch(url, {'new_payment_date': day(3)}).data)
        self.assertEqual(self.client.patch(url, {'test_date': day(1), 'new_payment_date': day(3)}).status_code, 200)

    def test_level_is_needed_before_payment(self):
        enrollment = self.enroll(self.now, level=False)
        self.assertEqual(self.pay(enrollment, '45.00').status_code, 400)
        self.client.patch(f'/api/enrollments/{enrollment.pk}/', {'level': self.level.pk, 'test_score': '60'})
        response = self.pay(enrollment, '45.00')
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(response.data['stage'], 'enrolled')

    def test_payment_guards(self):
        enrollment = self.enroll(self.now)
        self.assertEqual(self.pay(enrollment, '1.00').status_code, 400)
        self.assertEqual(self.pay(enrollment, '45.00').status_code, 201)
        self.assertEqual(self.pay(enrollment, '45.00').status_code, 400)
        self.assertEqual(Payment.objects.count(), 1)
        url = f'/api/enrollments/{enrollment.pk}/'
        self.assertEqual(self.client.patch(url, {'building': self.other_building.pk}).status_code, 400)
        self.assertEqual(self.client.patch(url, {'level': None}, format='json').status_code, 400)

    def test_payment_needs_a_fee(self):
        enrollment = self.enroll(self.now)
        Enrollment.objects.update(building=self.other_building)
        self.assertIn('No new student fee', str(self.pay(enrollment, '45.00').data))

    def test_old_student_pays_old_fee(self):
        paid = self.enroll(self.last, paid=True, name='Paid before')
        unpaid = self.enroll(self.last, name='Never paid')
        found = self.client.get('/api/returning-students/', {'intake': self.now.pk}).data
        self.assertEqual([s['full_name'] for s in found], ['Paid before'])
        body = {'intake': self.now.pk, 'building': self.building.pk, 'level': self.level.pk}
        add = lambda e: self.client.post('/api/enrollments/', {**body, 'student': e.student_id}, format='json')
        self.assertEqual(add(unpaid).status_code, 400)
        response = add(paid)
        self.assertEqual((response.status_code, response.data['kind']), (201, 'old'))
        self.assertEqual(add(paid).status_code, 400)
        response = self.pay(Enrollment.objects.get(pk=response.data['id']), '35.00')
        self.assertEqual(response.data['payment']['tuition'], '30.00')

    def test_lists_and_summary(self):
        self.enroll(self.now, level=False, name='A')
        self.enroll(self.now, name='B')
        self.enroll(self.now, paid=True, name='C')
        for stage, name in (('waiting_test', 'A'), ('waiting_payment', 'B'), ('enrolled', 'C')):
            data = self.client.get('/api/enrollments/', {'intake': self.now.pk, 'stage': stage}).data
            self.assertEqual([e['student']['full_name'] for e in data['results']], [name])
        code = Student.objects.get(full_name='B').code
        data = self.client.get('/api/enrollments/', {'intake': self.now.pk, 'search': code}).data
        self.assertEqual(data['count'], 1)
        summary = self.client.get(f'/api/intakes/{self.now.pk}/summary/').data
        self.assertEqual((summary['new_waiting_test'], summary['new_enrolled'], summary['collected']), (1, 1, 45))

    def test_rows_in_use_cannot_be_deleted(self):
        self.enroll(self.now)
        for url in (f'levels/{self.level.pk}', f'buildings/{self.building.pk}', f'intakes/{self.now.pk}'):
            self.assertEqual(self.client.delete(f'/api/{url}/').status_code, 400, url)

    def test_buildings_are_separate(self):
        here, there = self.building.pk, self.other_building.pk
        self.enroll(self.now, paid=True, name='Here')
        moved = self.enroll(self.now, level=False, name='There')
        old = self.enroll(self.last, paid=True, name='Old there')
        Enrollment.objects.filter(pk__in=[moved.pk, old.pk]).update(building=there)
        summary = f'/api/intakes/{self.now.pk}/summary/'
        mine, theirs = (self.client.get(summary, {'building': b}).data for b in (here, there))
        keys = ('new_enrolled', 'new_waiting_test', 'returning_not_added', 'collected')
        self.assertEqual([mine[k] for k in keys], [1, 0, 0, 45])
        self.assertEqual([theirs[k] for k in keys], [0, 1, 1, 0])
        for building, names in ((here, []), (there, ['Old there'])):
            found = self.client.get('/api/returning-students/', {'intake': self.now.pk, 'building': building}).data
            self.assertEqual([s['full_name'] for s in found], names)
        found = self.client.get('/api/students/', {'intake': self.now.pk, 'search': 'here'}).data
        self.assertEqual({s['full_name']: s['building'] for s in found},
                         {'Here': here, 'There': there, 'Old there': there})

    def test_students_grouped_by_level(self):
        high = Level.objects.get(name='7B')
        for name, level in (('Zed', self.level), ('Amy', self.level), ('Bob', high)):
            enrollment = self.enroll(self.now, name=name)
            Enrollment.objects.filter(pk=enrollment.pk).update(level=level)
        self.enroll(self.now, level=False, name='Cat')
        query = {'intake': self.now.pk, 'building': self.building.pk}
        counts = self.client.get('/api/enrollments/levels/', query).data
        self.assertEqual({c['level']: c['count'] for c in counts}, {self.level.pk: 2, high.pk: 1, None: 1})

        def names(**extra):
            rows = self.client.get('/api/enrollments/', {**query, **extra}).data['results']
            return [r['student']['full_name'] for r in rows]
        self.assertEqual(names(), ['Amy', 'Bob', 'Cat', 'Zed'])
        self.assertEqual(names(level=self.level.pk), ['Amy', 'Zed'])
        self.assertEqual(names(level='none'), ['Cat'])

    def test_only_staff_can_register(self):
        response = self.public.post('/api/register/', {'intake': self.now.pk, **self.form}, format='json')
        self.assertEqual(response.status_code, 403)
        self.assertEqual(Student.objects.count(), 0)

    def test_front_desk_finds_students_and_their_next_step(self):
        self.enroll(self.last, paid=True, name='Desk Old')
        self.enroll(self.last, name='Desk Never')
        self.enroll(self.now, level=False, name='Desk Test')
        self.enroll(self.now, name='Desk Pay')
        found = self.client.get('/api/students/', {'intake': self.now.pk, 'search': 'desk'}).data
        self.assertEqual({s['full_name']: s['stage'] for s in found}, {
            'Desk Old': 'returning', 'Desk Never': 'not_registered',
            'Desk Test': 'waiting_test', 'Desk Pay': 'waiting_payment'})

    def test_student_page_and_corrections(self):
        student = self.enroll(self.last, paid=True).student
        url = f'/api/students/{student.pk}/'
        data = self.client.get(url, {'intake': self.now.pk}).data
        self.assertEqual((data['stage'], len(data['history'])), ('returning', 1))
        self.assertEqual(self.client.patch(url, {'phone': '012 111 222'}).data['phone'], '012111222')
        self.assertEqual(self.client.patch(url, {'phone': 'x'}).status_code, 400)

    def test_staff_pages_need_staff_login(self):
        user = get_user_model().objects.create_user('someone', password='pw-someone-1')
        plain = APIClient()
        plain.force_authenticate(user)
        for path in ('info', 'teachers', 'classes', 'salaries', 'students', 'enrollments', 'returning-students', 'fees', 'levels', 'buildings', 'intakes'):
            self.assertEqual(self.public.get(f'/api/{path}/').status_code, 403, path)
            self.assertEqual(plain.get(f'/api/{path}/').status_code, 403, path)

    def test_login_needs_csrf_and_staff(self):
        client = APIClient(enforce_csrf_checks=True)
        body = {'username': 'office', 'password': 'pw-office-1'}
        self.assertEqual(client.post('/api/auth/login/', body, format='json').status_code, 403)
        client.get('/api/auth/me/')
        token = {'HTTP_X_CSRFTOKEN': client.cookies['csrftoken'].value}
        wrong = client.post('/api/auth/login/', {**body, 'password': 'no'}, format='json', **token)
        self.assertEqual(wrong.status_code, 400)
        self.assertEqual(client.post('/api/auth/login/', body, format='json', **token).status_code, 200)
        self.assertEqual(client.get('/api/auth/me/').data['user'], {'username': 'office', 'is_boss': False})

    def new_class(self, **changes):
        return self.client.post('/api/classes/', {
            'intake': self.now.pk, 'building': self.building.pk, 'level': self.level.pk,
            'days': 'weekday', 'start_time': '11:00', **changes}, format='json')

    def test_class_times(self):
        self.assertEqual(str(self.new_class().data['end_time']), '12:00:00')
        self.assertEqual(str(self.new_class(days='weekend', start_time='12:30').data['end_time']), '15:00:00')
        self.assertEqual(self.new_class(start_time='19:00').status_code, 201)
        self.assertEqual(self.new_class(days='weekend', start_time='15:00').status_code, 201)
        for bad in ({'start_time': '10:00'}, {'start_time': '19:30'}, {'days': 'weekend', 'start_time': '11:00'},
                    {'days': 'weekend', 'start_time': '17:30'}):
            self.assertIn('start_time', self.new_class(**bad).data, bad)

    def test_teacher_can_use_many_buildings_but_not_at_once(self):
        teacher = Teacher.objects.create(full_name='T', phone='012000000').pk
        other = self.other_building.pk
        self.assertEqual(self.new_class(teacher=teacher).status_code, 201)
        self.assertIn('teacher', self.new_class(teacher=teacher, building=other).data)
        self.assertEqual(self.new_class(teacher=teacher, building=other, start_time='12:00').status_code, 201)
        self.assertEqual(self.new_class(teacher=teacher, days='weekend', start_time='12:30').status_code, 201)
        self.assertIn('teacher', self.new_class(teacher=teacher, days='weekend', start_time='12:30', building=other).data)

    def test_room_is_used_once_at_a_time(self):
        self.assertEqual(self.new_class(room='A1').status_code, 201)
        self.assertIn('room', self.new_class(room='a1').data)
        self.assertEqual(self.new_class(room='A1', building=self.other_building.pk).status_code, 201)

    def test_office_places_paid_students_in_a_class(self):
        made = self.new_class(max_students=1).data['id']
        elsewhere = self.new_class(building=self.other_building.pk).data['id']
        first, second = self.enroll(self.now, paid=True), self.enroll(self.now, paid=True)
        unpaid = self.enroll(self.now)

        def place(enrollment, school_class):
            return self.client.patch(f'/api/enrollments/{enrollment.pk}/', {'school_class': school_class},
                                     format='json')
        self.assertEqual(place(unpaid, made).status_code, 400)
        self.assertEqual(place(first, elsewhere).status_code, 400)
        self.assertEqual(place(first, made).status_code, 200)
        self.assertIn('full', str(place(second, made).data))
        self.assertEqual(self.client.delete(f'/api/classes/{made}/').status_code, 400)
        self.assertIn('building', self.client.patch(
            f'/api/classes/{made}/', {'building': self.other_building.pk}).data)
        count = self.client.get(f'/api/intakes/{self.now.pk}/summary/').data['without_class']
        self.assertEqual(count, 1)
        level = Level.objects.get(name='1A')
        self.client.patch(f'/api/enrollments/{first.pk}/', {'level': level.pk}, format='json')
        first.refresh_from_db()
        self.assertEqual((first.level, first.school_class), (level, None))

    def test_changing_building_leaves_the_class(self):
        # An admin deletes a payment made in the wrong building. Then the office changes the building.
        enrollment = self.enroll(self.now, paid=True)
        url = f'/api/enrollments/{enrollment.pk}/'
        self.client.patch(url, {'school_class': self.new_class().data['id']}, format='json')
        Payment.objects.all().delete()
        response = self.client.patch(url, {'building': self.other_building.pk}, format='json')
        self.assertEqual((response.status_code, response.data['school_class']), (200, None))

    def test_class_limit_cannot_be_less_than_its_students(self):
        made = self.new_class().data['id']
        for name in ('A', 'B'):
            enrollment = self.enroll(self.now, paid=True, name=name)
            self.client.patch(f'/api/enrollments/{enrollment.pk}/', {'school_class': made}, format='json')
        url = f'/api/classes/{made}/'
        response = self.client.patch(url, {'max_students': 1}, format='json')
        self.assertEqual((response.status_code, list(response.data)), (400, ['max_students']))
        self.assertEqual(self.client.patch(url, {'max_students': 2}, format='json').status_code, 200)

    def test_search_ignores_spaces_in_phone_and_name(self):
        self.register()
        for text in ('012345678', '012 345 678', '012-345', 'sok  dara'):
            found = self.client.get('/api/students/', {'intake': self.now.pk, 'search': text}).data
            self.assertEqual([s['full_name'] for s in found], ['Sok Dara'], text)
        found = self.client.get('/api/students/', {'intake': self.now.pk, 'search': '-'}).data
        self.assertEqual(found, [])

    def test_logout_works_after_the_login_has_ended(self):
        self.assertEqual(self.public.post('/api/auth/logout/').status_code, 204)

    def test_only_boss_sees_salaries(self):
        teacher = Teacher.objects.create(full_name='T', phone='012000000', monthly_salary=300)
        self.assertNotIn('monthly_salary', self.client.get('/api/teachers/').data[0])
        self.client.patch(f'/api/teachers/{teacher.pk}/', {'monthly_salary': '999', 'phone': '012111111'})
        teacher.refresh_from_db()
        self.assertEqual((teacher.monthly_salary, teacher.phone), (300, '012111111'))
        self.assertEqual(self.client.get('/api/salaries/', {'month': '2026-12'}).status_code, 403)
        body = {'teacher': teacher.pk, 'month': '2026-12-01', 'amount': '300'}
        self.assertEqual(self.client.post('/api/salaries/', body, format='json').status_code, 403)

    def test_salary_once_a_month(self):
        self.client.force_authenticate(get_user_model().objects.create_superuser('boss', password='pw-boss-1'))
        teacher = self.client.post('/api/teachers/', {'full_name': 'T', 'phone': '012 000 000',
                                                      'monthly_salary': '200'}, format='json').data
        body = {'teacher': teacher['id'], 'month': '2026-12-15', 'amount': '200'}
        self.assertEqual(self.client.post('/api/salaries/', body, format='json').status_code, 201)
        self.assertIn('already been paid', str(self.client.post('/api/salaries/', body, format='json').data))
        paid = self.client.get('/api/salaries/', {'month': '2026-12'}).data
        self.assertEqual([(p['amount'], p['paid_by']) for p in paid], [('200.00', 'boss')])
        self.assertEqual(self.client.get('/api/teachers/').data[0]['monthly_salary'], '200.00')
        self.assertEqual(self.client.get('/api/salaries/').status_code, 400)
        self.assertEqual(self.client.delete(f"/api/teachers/{teacher['id']}/").status_code, 400)

    def test_login_tries_are_limited(self):
        body = {'username': 'office', 'password': 'wrong'}
        for _ in range(5):
            self.assertEqual(self.public.post('/api/auth/login/', body, format='json').status_code, 400)
            self.assertEqual(self.public.post('/admin/login/', body).status_code, 200)
        # Both pages share one limit of 10 a minute. Even the right password must wait now.
        body['password'] = 'pw-office-1'
        self.assertEqual(self.public.post('/api/auth/login/', body, format='json').status_code, 429)
        self.assertEqual(self.public.post('/admin/login/', body).status_code, 429)
        self.assertEqual(self.public.get('/admin/login/').status_code, 200)

    def test_seed_demo_runs(self):
        Fee.objects.all().delete()
        Intake.objects.all().delete()
        call_command('seed_demo', verbosity=0)
        self.assertEqual(Enrollment.objects.count(), 9)
