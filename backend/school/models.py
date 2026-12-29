# MODELS: the database tables. Each class is one table, each field is one column.
#
# After you add, remove or change a field here, run in backend/:
#     .venv\Scripts\python manage.py makemigrations
#     .venv\Scripts\python manage.py migrate
#
# How the tables connect:
#     Student -> Enrollment (one for each intake) -> Payment (one for each enrollment)
#     An Enrollment also has a Building, a Level and a SchoolClass.
#     Teacher -> SchoolClass, and Teacher -> SalaryPayment (one for each month)
#
# on_delete=PROTECT means: "do not allow deleting this while something still uses it".

from datetime import datetime, time, timedelta

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q
from django.utils import timezone


# C1, C2 and C3. Staff can rename them on the Setup page.
class Building(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ['id']

    def __str__(self):
        return self.name


# Pre0 to 12. Staff can add, rename and remove levels on the Setup page.
class Level(models.Model):
    name = models.CharField(max_length=100, unique=True)
    order = models.PositiveSmallIntegerField(default=0, help_text='Lowest level first')

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.name


# New and old students pay different fees.
class StudentKind(models.TextChoices):
    NEW = 'new', 'New student'
    OLD = 'old', 'Old student'


class Fee(models.Model):
    """What one kind of student pays in one building."""

    building = models.ForeignKey(Building, on_delete=models.CASCADE, related_name='fees')
    kind = models.CharField(max_length=3, choices=StudentKind)
    tuition = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    book = models.DecimalField(max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(0)])

    class Meta:
        ordering = ['building_id', 'kind']
        constraints = [models.UniqueConstraint(fields=['building', 'kind'], name='one_fee_per_building_and_kind')]

    def __str__(self):
        return f'{self.building} / {self.get_kind_display()}'


class Intake(models.Model):
    """One six-month round: registration, placement test, then payment days."""

    name = models.CharField(max_length=100, unique=True)
    registration_opens = models.DateField(unique=True)
    registration_closes = models.DateField()
    test_date = models.DateField(null=True, blank=True)
    new_payment_date = models.DateField(null=True, blank=True)
    old_payment_date = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ['-registration_opens']

    def __str__(self):
        return self.name

    @property
    # True when today is inside the registration dates.
    def is_open(self):
        return self.registration_opens <= timezone.localdate() <= self.registration_closes

    @classmethod
    def current(cls):
        """The latest intake whose registration has started."""
        return cls.objects.filter(registration_opens__lte=timezone.localdate()).first()


# The person. Their level, building and payments are in Enrollment, because these change every intake.
class Student(models.Model):
    class Gender(models.TextChoices):
        FEMALE = 'F', 'Female'
        MALE = 'M', 'Male'

    full_name = models.CharField(max_length=150)
    gender = models.CharField(max_length=1, choices=Gender, blank=True)
    date_of_birth = models.DateField()
    phone = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['full_name', 'id']

    def __str__(self):
        return f'{self.code} {self.full_name}'

    @property
    # The student number, for example C00012. It is made from the id, so it is not saved.
    def code(self):
        return f'C{self.pk:05d}'


# To add teacher details (address, start date...), see "Example 1" in GUIDE.md.
class Teacher(models.Model):
    full_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20)
    date_of_birth = models.DateField(null=True, blank=True)
    # Hidden from normal staff. See TeacherSerializer in serializers.py.
    monthly_salary = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True,
                                         validators=[MinValueValidator(0)])
    is_active = models.BooleanField(default=True, help_text='Untick when the teacher leaves the school')

    class Meta:
        ordering = ['full_name', 'id']

    def __str__(self):
        return self.full_name


class SchoolClass(models.Model):
    """One level taught at one time in one building, for one intake."""

    class Days(models.TextChoices):
        WEEKDAY = 'weekday', 'Mon-Fri'
        WEEKEND = 'weekend', 'Sat-Sun'

    # How long one lesson is. Change the lesson length here.
    LENGTH = {Days.WEEKDAY: timedelta(hours=1), Days.WEEKEND: timedelta(hours=2, minutes=30)}
    # The start times staff can choose.
    # If you change these, also change `starts` in frontend/src/components/ClassForm.vue.
    STARTS = {
        Days.WEEKDAY: [time(hour) for hour in range(11, 20)],  # last lesson ends at 20:00
        Days.WEEKEND: [time(12, 30), time(15)],  # 12:30 to 17:30
    }

    intake = models.ForeignKey(Intake, on_delete=models.PROTECT, related_name='classes')
    building = models.ForeignKey(Building, on_delete=models.PROTECT, related_name='classes')
    level = models.ForeignKey(Level, on_delete=models.PROTECT, related_name='classes')
    days = models.CharField(max_length=7, choices=Days)
    start_time = models.TimeField()
    teacher = models.ForeignKey(Teacher, on_delete=models.PROTECT, null=True, blank=True, related_name='classes')
    room = models.CharField(max_length=50, blank=True)
    # Empty means there is no limit.
    max_students = models.PositiveSmallIntegerField(null=True, blank=True, validators=[MinValueValidator(1)])

    class Meta:
        ordering = ['days', 'start_time', 'building_id', 'level__order', 'id']
        verbose_name_plural = 'classes'

    def __str__(self):
        return f'{self.level} {self.get_days_display()} {self.start_time:%H:%M} ({self.building})'

    @staticmethod
    def end_of(days, start):
        return (datetime.combine(datetime.min, start) + SchoolClass.LENGTH[days]).time()

    @property
    def end_time(self):
        return self.end_of(self.days, self.start_time)


class Enrollment(models.Model):
    """A student taking part in one intake, as a new or an old student."""

    # The steps of a student: waiting_test -> waiting_payment -> enrolled.
    # These are used to filter lists. The `stage` property below must follow the same rules.
    WAITING_TEST = Q(level__isnull=True)
    WAITING_PAYMENT = Q(level__isnull=False, payment__isnull=True)
    ENROLLED = Q(payment__isnull=False)
    STAGES = {'waiting_test': WAITING_TEST, 'waiting_payment': WAITING_PAYMENT, 'enrolled': ENROLLED}

    student = models.ForeignKey(Student, on_delete=models.PROTECT, related_name='enrollments')
    intake = models.ForeignKey(Intake, on_delete=models.PROTECT, related_name='enrollments')
    kind = models.CharField(max_length=3, choices=StudentKind)
    building = models.ForeignKey(Building, on_delete=models.PROTECT, related_name='enrollments')
    # Empty until the student has a test result.
    level = models.ForeignKey(Level, on_delete=models.PROTECT, null=True, blank=True, related_name='enrollments')
    # Empty until the office chooses a class.
    school_class = models.ForeignKey(SchoolClass, on_delete=models.PROTECT, null=True, blank=True,
                                     related_name='enrollments')
    test_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True,
                                     validators=[MinValueValidator(0)])
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['student__full_name', 'id']
        constraints = [models.UniqueConstraint(fields=['student', 'intake'], name='one_enrollment_per_intake')]

    def __str__(self):
        return f'{self.student} / {self.intake}'

    @property
    def stage(self):
        if self.level_id is None:
            return 'waiting_test'
        return 'enrolled' if hasattr(self, 'payment') else 'waiting_payment'


class Payment(models.Model):
    """Amounts are copied from the fee, so later fee changes never alter old receipts."""

    enrollment = models.OneToOneField(Enrollment, on_delete=models.PROTECT, related_name='payment')
    tuition = models.DecimalField(max_digits=10, decimal_places=2)
    book = models.DecimalField(max_digits=10, decimal_places=2)
    paid_at = models.DateTimeField(default=timezone.now)
    received_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='+')

    def __str__(self):
        return self.receipt_no

    @property
    # The number printed on the receipt, for example R000012.
    def receipt_no(self):
        return f'R{self.pk:06d}'

    @property
    def total(self):
        return self.tuition + self.book


class SalaryPayment(models.Model):
    """What the school paid a teacher for one month."""

    teacher = models.ForeignKey(Teacher, on_delete=models.PROTECT, related_name='salaries')
    month = models.DateField(help_text='First day of the month')
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    note = models.CharField(max_length=200, blank=True)
    paid_at = models.DateTimeField(default=timezone.now)
    paid_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='+')

    class Meta:
        ordering = ['-month', 'teacher__full_name']
        constraints = [models.UniqueConstraint(fields=['teacher', 'month'], name='one_salary_per_month')]

    def __str__(self):
        return f'{self.teacher} {self.month:%Y-%m}'
