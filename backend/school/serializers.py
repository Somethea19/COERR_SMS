# SERIALIZERS: turn database rows into JSON for the website, and check what staff type in.
#
# - `fields = [...]` is the list of columns the website can see. A new column in models.py
#   does not appear on the website until you add its name here.
# - `validate...` functions are the school's rules. `raise serializers.ValidationError`
#   stops the save and shows the message to staff.

import re

from django.db import transaction
from django.db.models import OuterRef, Q, Subquery
from django.utils import timezone
from rest_framework import serializers

from .models import (
    Building, Enrollment, Fee, Intake, Level, Payment, SalaryPayment, SchoolClass, Student, StudentKind, Teacher,
)

# New students can register once every 6 months. Change the number here.
INTAKE_GAP_MONTHS = 6


class BuildingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Building
        fields = ['id', 'name']


class LevelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Level
        fields = ['id', 'name', 'order']


class FeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Fee
        fields = ['id', 'building', 'kind', 'tuition', 'book']


# Rules for the dates of an intake.
class IntakeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Intake
        fields = ['id', 'name', 'registration_opens', 'registration_closes', 'test_date',
                  'new_payment_date', 'old_payment_date', 'is_open']

    def validate(self, attrs):
        def value(name):
            return attrs[name] if name in attrs else getattr(self.instance, name, None)

        opens, closes = value('registration_opens'), value('registration_closes')
        test, new_pay = value('test_date'), value('new_payment_date')
        errors = {}
        if closes < opens:
            errors['registration_closes'] = 'Registration must close on or after the day it opens.'
        if test and test < closes:
            errors['test_date'] = 'The test must be on or after the day registration closes.'
        if new_pay and not test:
            errors['new_payment_date'] = 'Set the test date first.'
        elif new_pay and new_pay < test:
            errors['new_payment_date'] = 'New students pay on or after the test date.'

        # Compared by calendar month, so 5 January and 2 July still count as six months apart.
        for other in Intake.objects.exclude(pk=getattr(self.instance, 'pk', None)):
            gap = (opens.year - other.registration_opens.year) * 12 + opens.month - other.registration_opens.month
            if abs(gap) < INTAKE_GAP_MONTHS:
                errors['registration_opens'] = (
                    f'Registration opens once every {INTAKE_GAP_MONTHS} months. '
                    f'"{other.name}" opens on {other.registration_opens:%d %b %Y}.')
                break
        if errors:
            raise serializers.ValidationError(errors)
        return attrs


def clean_phone(text):
    """Phones are saved without spaces and dashes. Search uses this too, so '012 345' finds '012345678'."""
    return re.sub(r'[\s().-]', '', text)


class PersonRules:
    """Checks shared by student and teacher details."""

    def validate_full_name(self, value):
        return ' '.join(value.split())

    def validate_date_of_birth(self, value):
        if value and (value >= timezone.localdate() or value.year < 1900):
            raise serializers.ValidationError('Enter a real date of birth.')
        return value

    # Phone: spaces and dashes are removed, then 8 to 15 digits are needed.
    def validate_phone(self, value):
        cleaned = clean_phone(value)
        if not re.fullmatch(r'\+?[0-9]{8,15}', cleaned):
            raise serializers.ValidationError('Enter a phone number with 8 to 15 digits.')
        return cleaned


class StudentSerializer(PersonRules, serializers.ModelSerializer):
    class Meta:
        model = Student
        fields = ['id', 'code', 'full_name', 'gender', 'date_of_birth', 'phone']


class PaymentSerializer(serializers.ModelSerializer):
    received_by = serializers.CharField(source='received_by.username')

    class Meta:
        model = Payment
        fields = ['receipt_no', 'tuition', 'book', 'total', 'paid_at', 'received_by']


# Rules for changing a student's level, building or class.
class EnrollmentSerializer(serializers.ModelSerializer):
    """Reads every enrollment. Edits are limited to test result, level, building and class."""

    student = StudentSerializer(read_only=True)
    payment = PaymentSerializer(read_only=True)

    class Meta:
        model = Enrollment
        fields = ['id', 'student', 'intake', 'kind', 'building', 'level', 'school_class', 'test_score',
                  'stage', 'payment']
        read_only_fields = ['intake', 'kind']

    def validate(self, attrs):
        if self.instance and hasattr(self.instance, 'payment'):
            if 'building' in attrs and attrs['building'] != self.instance.building:
                raise serializers.ValidationError(
                    {'building': 'This student has already paid the fee for their building.'})
            if 'level' in attrs and attrs['level'] is None:
                raise serializers.ValidationError({'level': 'A student who has paid must keep a level.'})
        if self.instance:
            level = attrs.get('level', self.instance.level)
            building = attrs.get('building', self.instance.building)
            moved = (level, building) != (self.instance.level, self.instance.building)
            if moved and 'school_class' not in attrs:
                attrs['school_class'] = None  # the old class is for another level or building
            if attrs.get('school_class'):
                self.check_class(attrs['school_class'], level)
        return attrs

    # A student can join a class only after paying, and only in the same building and level.
    def check_class(self, school_class, level):
        enrollment = self.instance
        if not hasattr(enrollment, 'payment'):
            raise serializers.ValidationError({'school_class': 'Take payment before choosing a class.'})
        if (school_class.intake_id, school_class.building_id, school_class.level_id) != (
                enrollment.intake_id, enrollment.building_id, level.pk):
            raise serializers.ValidationError(
                {'school_class': "This class is not for the student's intake, building and level."})
        if school_class.max_students:
            others = school_class.enrollments.exclude(pk=enrollment.pk).count()
            if others >= school_class.max_students:
                raise serializers.ValidationError({'school_class': 'This class is full.'})


# To show a new teacher detail on the website, add its name to `fields`.
class TeacherSerializer(PersonRules, serializers.ModelSerializer):
    class Meta:
        model = Teacher
        fields = ['id', 'full_name', 'phone', 'date_of_birth', 'is_active', 'monthly_salary']

    def get_fields(self):
        fields = super().get_fields()
        if not self.context['request'].user.is_superuser:
            del fields['monthly_salary']  # only the boss and admin see or change it
        return fields


# Rule: a teacher is paid once for each month.
class SalarySerializer(serializers.ModelSerializer):
    paid_by = serializers.CharField(source='paid_by.username', read_only=True)

    class Meta:
        model = SalaryPayment
        fields = ['id', 'teacher', 'month', 'amount', 'note', 'paid_at', 'paid_by']
        read_only_fields = ['paid_at']
        validators = []  # replaced below by a message staff can understand

    def validate(self, attrs):
        attrs['month'] = attrs['month'].replace(day=1)
        if SalaryPayment.objects.filter(teacher=attrs['teacher'], month=attrs['month']).exists():
            raise serializers.ValidationError(
                {'detail': f'{attrs["teacher"]} has already been paid for {attrs["month"]:%B %Y}.'})
        return attrs


# Rules for a class: allowed start times, no teacher or room used twice at the same time.
class SchoolClassSerializer(serializers.ModelSerializer):
    student_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = SchoolClass
        fields = ['id', 'intake', 'building', 'level', 'days', 'start_time', 'end_time', 'teacher', 'room',
                  'max_students', 'student_count']

    def validate(self, attrs):
        def value(name):
            return attrs[name] if name in attrs else getattr(self.instance, name, None)

        students = self.instance.enrollments.count() if self.instance else 0
        limit = value('max_students')
        if limit and limit < students:
            raise serializers.ValidationError({'max_students': f'This class already has {students} students.'})
        if students:
            for name in ('intake', 'building', 'level'):
                if value(name) != getattr(self.instance, name):
                    raise serializers.ValidationError(
                        {name: f'This class has students, so its {name} cannot change.'})

        days, start = value('days'), value('start_time')
        if start not in SchoolClass.STARTS[days]:
            starts = ', '.join(f'{t:%H:%M}' for t in SchoolClass.STARTS[days])
            raise serializers.ValidationError({'start_time': f'Choose one of these start times: {starts}.'})

        # Find the classes that overlap this one, then look for the same teacher or room.
        end = SchoolClass.end_of(days, start)
        same_time = [c for c in SchoolClass.objects.filter(intake=value('intake'), days=days)
                     .exclude(pk=getattr(self.instance, 'pk', None)).select_related('level', 'building')
                     if c.start_time < end and start < c.end_time]
        teacher, room = value('teacher'), (value('room') or '').casefold()
        for other in same_time:
            if teacher and other.teacher_id == teacher.pk:
                raise serializers.ValidationError({'teacher': f'{teacher} already teaches {other} at this time.'})
            if room and other.building_id == value('building').pk and other.room.casefold() == room:
                raise serializers.ValidationError({'room': f'This room is used by {other} at this time.'})
        return attrs


def returning_students(intake, building=None):
    """Students who paid in an earlier intake and are not in this one yet.

    With a building, only those whose last paid intake was there.
    """
    last_paid = Enrollment.objects.filter(
        student=OuterRef('pk'), payment__isnull=False,
        intake__registration_opens__lt=intake.registration_opens).order_by('-intake__registration_opens')
    students = Student.objects.annotate(last_building=Subquery(last_paid.values('building')[:1]))
    if building:
        students = students.filter(last_building=building)
    return (students
            .filter(enrollments__payment__isnull=False,
                    enrollments__intake__registration_opens__lt=intake.registration_opens)
            .exclude(enrollments__intake=intake)
            .distinct())


class ReturningEnrollmentSerializer(serializers.ModelSerializer):
    """Adds an old student to an intake. They keep a level, so there is no test."""

    class Meta:
        model = Enrollment
        fields = ['student', 'intake', 'building', 'level']
        extra_kwargs = {'level': {'required': True, 'allow_null': False}}

    def validate(self, attrs):
        if not returning_students(attrs['intake']).filter(pk=attrs['student'].pk).exists():
            raise serializers.ValidationError(
                {'student': 'Only students who paid in an earlier intake can be added as old students.'})
        return attrs

    def create(self, validated_data):
        return Enrollment.objects.create(kind=StudentKind.OLD, **validated_data)


class RegistrationSerializer(PersonRules, serializers.Serializer):
    """Staff register a new student at the school."""

    intake = serializers.PrimaryKeyRelatedField(queryset=Intake.objects.all())
    full_name = serializers.CharField(max_length=150)
    gender = serializers.ChoiceField(Student.Gender.choices, required=False, allow_blank=True)
    date_of_birth = serializers.DateField()
    phone = serializers.CharField(max_length=20)
    building = serializers.PrimaryKeyRelatedField(queryset=Building.objects.all())

    def validate_intake(self, intake):
        if not intake.is_open:
            raise serializers.ValidationError(f'Registration for {intake.name} is not open today.')
        return intake

    @transaction.atomic
    def create(self, validated_data):
        # Locking the intake makes a double click wait, so it is caught as a duplicate.
        intake = Intake.objects.select_for_update().get(pk=validated_data.pop('intake').pk)
        building = validated_data.pop('building')
        student = Student.objects.filter(
            full_name=validated_data['full_name'],
            date_of_birth=validated_data['date_of_birth'],
            phone=validated_data['phone'],
        ).first()
        if student and student.enrollments.filter(Q(intake=intake) | Q(payment__isnull=False)).exists():
            raise serializers.ValidationError(
                {'detail': f'This student is already in the system as {student.code}.'})
        # Someone who registered before but never paid starts again as a new student.
        student = student or Student.objects.create(**validated_data)
        return Enrollment.objects.create(
            student=student, intake=intake, building=building, kind=StudentKind.NEW)
