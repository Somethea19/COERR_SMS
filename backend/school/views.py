# VIEWS: answer the requests that come from the website.
#
# The addresses are in urls.py, and the checks are in serializers.py.
# Only logged-in staff can use these views (see DEFAULT_PERMISSION_CLASSES in config/settings.py).
# Views with AllowAny work without login. Views with IsBoss are for the boss and admin only.

from datetime import date

from django.conf import settings
from django.contrib import admin
from django.contrib.auth import authenticate, login, logout
from django.db import transaction
from django.db.models import Count, ProtectedError, Q, Sum
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny, BasePermission
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from .models import (
    Building, Enrollment, Fee, Intake, Level, Payment, SalaryPayment, SchoolClass, Student, StudentKind, Teacher,
)
from .serializers import (
    BuildingSerializer, EnrollmentSerializer, FeeSerializer, IntakeSerializer, LevelSerializer,
    RegistrationSerializer, ReturningEnrollmentSerializer, SalarySerializer, SchoolClassSerializer,
    StudentSerializer, TeacherSerializer, clean_phone, returning_students,
)


# What the website knows about the logged-in person.
def user_data(user):
    return {'username': user.username, 'is_boss': user.is_superuser} if user.is_authenticated and user.is_staff else None


# Reads ?intake=... from the address. Most lists need to know which intake.
def intake_from_query(request):
    pk = request.query_params.get('intake', '')
    if not pk.isdigit():
        raise ValidationError({'intake': 'Choose an intake.'})
    return get_object_or_404(Intake, pk=pk)


def building_from_query(request):
    """The chosen building's id, or None for the whole school."""
    pk = request.query_params.get('building', '')
    return int(pk) if pk.isdigit() else None


# ---- Login ----

@method_decorator(ensure_csrf_cookie, name='dispatch')
class MeView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({'user': user_data(request.user)})


@method_decorator(csrf_protect, name='dispatch')
class LoginView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'login'

    def post(self, request):
        user = authenticate(request, username=str(request.data.get('username', '')),
                            password=str(request.data.get('password', '')))
        if not user or not user.is_staff:
            raise ValidationError({'detail': 'Wrong username or password.'})
        login(request, user)
        return Response({'user': user_data(user)})


def admin_login(request, extra_context=None):
    """The login page of /admin/, with the same limit as LoginView. Django's own page has none."""
    if request.method == 'POST' and not ScopedRateThrottle().allow_request(request, LoginView):
        return HttpResponse('Too many tries. Wait a minute and try again.', status=429)
    return admin.site.login(request, extra_context)


class LogoutView(APIView):
    permission_classes = [AllowAny]  # so Log out also works when the login has already ended

    def post(self, request):
        logout(request)
        return Response(status=status.HTTP_204_NO_CONTENT)


# ---- Staff ----

# The intake to open first, and the money used by the school.
class InfoView(APIView):
    def get(self, request):
        current = Intake.current()
        return Response({'current_intake': current and current.pk, 'currency': settings.CURRENCY})


# The Register page. The rules are in RegistrationSerializer.
class RegisterView(APIView):
    def post(self, request):
        serializer = RegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(EnrollmentSerializer(serializer.save()).data, status=status.HTTP_201_CREATED)


class StudentViewSet(mixins.UpdateModelMixin, viewsets.GenericViewSet):
    """Finds any student, from any intake, and says where they are in the chosen one."""

    queryset = Student.objects.all()
    serializer_class = StudentSerializer

    # Adds the student's step in this intake. The website uses it to choose the next button
    # (see nextStep in frontend/src/format.js).
    def with_stage(self, student, intake):
        school_class = None
        enrollment = student.enrollments.filter(intake=intake).first()
        if enrollment:
            stage, kind = enrollment.stage, enrollment.kind
            school_class = enrollment.school_class_id
        elif returning_students(intake).filter(pk=student.pk).exists():
            stage, kind = 'returning', StudentKind.OLD
        else:
            stage, kind = 'not_registered', StudentKind.NEW
        latest = enrollment or student.enrollments.order_by('-intake__registration_opens').first()
        return {**StudentSerializer(student).data, 'building': latest and latest.building_id, 'stage': stage, 'kind': kind,
                'school_class': school_class}

    def list(self, request):
        intake = intake_from_query(request)
        search = request.query_params.get('search', '').strip()
        if not search:
            return Response([])
        students = Student.objects.filter(student_search(search, ''))[:20]
        return Response([self.with_stage(s, intake) for s in students])

    def retrieve(self, request, pk=None):
        student = self.get_object()
        history = student.enrollments.select_related('student', 'payment__received_by').order_by(
            '-intake__registration_opens')
        return Response({**self.with_stage(student, intake_from_query(request)),
                         'history': EnrollmentSerializer(history, many=True).data})


class SetupViewSet(viewsets.ModelViewSet):
    """Small lists the school maintains. Rows already in use cannot be deleted."""

    pagination_class = None

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError:
            raise ValidationError({'detail': f'"{instance}" is in use, so it cannot be deleted.'})


class BuildingViewSet(SetupViewSet):
    queryset = Building.objects.all()
    serializer_class = BuildingSerializer


class LevelViewSet(SetupViewSet):
    queryset = Level.objects.all()
    serializer_class = LevelSerializer


class FeeViewSet(SetupViewSet):
    queryset = Fee.objects.all()
    serializer_class = FeeSerializer


class IntakeViewSet(SetupViewSet):
    queryset = Intake.objects.all()
    serializer_class = IntakeSerializer

    @action(detail=True)
    def summary(self, request, pk=None):
        intake = self.get_object()
        building = building_from_query(request)
        enrollments = intake.enrollments.all()
        if building:
            enrollments = enrollments.filter(building=building)
        counts = {
            f'{kind}_{stage}': Count('id', filter=Q(kind=kind) & condition)
            for kind in StudentKind.values for stage, condition in Enrollment.STAGES.items()
        }
        money = Payment.objects.filter(enrollment__in=enrollments).aggregate(
            tuition=Sum('tuition', default=0), book=Sum('book', default=0))
        return Response({
            **enrollments.aggregate(**counts),
            'without_class': enrollments.filter(Enrollment.ENROLLED, school_class=None).count(),
            'returning_not_added': returning_students(intake, building).count(),
            'collected': money['tuition'] + money['book'],
        })


class TeacherViewSet(SetupViewSet):
    queryset = Teacher.objects.all()
    serializer_class = TeacherSerializer


class SchoolClassViewSet(SetupViewSet):
    queryset = SchoolClass.objects.annotate(student_count=Count('enrollments'))
    serializer_class = SchoolClassSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        return queryset.filter(intake=intake_from_query(self.request)) if self.action == 'list' else queryset


class IsBoss(BasePermission):
    """The boss and admin: accounts with superuser status."""

    def has_permission(self, request, view):
        return request.user.is_active and request.user.is_superuser


class SalaryViewSet(mixins.CreateModelMixin, mixins.ListModelMixin, viewsets.GenericViewSet):
    """Salaries are never edited here. A wrong one is corrected by an admin."""

    permission_classes = [IsBoss]
    queryset = SalaryPayment.objects.select_related('paid_by')
    serializer_class = SalarySerializer
    pagination_class = None

    def get_queryset(self):
        queryset = super().get_queryset()
        params = self.request.query_params
        if params.get('teacher', '').isdigit():
            return queryset.filter(teacher=params['teacher'])
        try:
            month = date.fromisoformat(f"{params.get('month', '')}-01")
        except ValueError:
            raise ValidationError({'month': 'Choose a month.'})
        return queryset.filter(month=month)

    def perform_create(self, serializer):
        serializer.save(paid_by=self.request.user)


class ReturningStudentsView(APIView):
    """Old students who can still be added to an intake, with their last building and level."""

    def get(self, request):
        intake = intake_from_query(request)
        students = returning_students(intake, building_from_query(request))
        search = request.query_params.get('search', '').strip()
        if search:
            students = students.filter(student_search(search, ''))
        result = []
        for student in students[:20]:
            last = (student.enrollments.filter(payment__isnull=False,
                                               intake__registration_opens__lt=intake.registration_opens)
                    .order_by('-intake__registration_opens').first())
            result.append({**StudentSerializer(student).data,
                           'last_building': last.building_id, 'last_level': last.level_id})
        return Response(result)


# Search by name, phone or student number. Used by every student search.
def student_search(text, prefix='student__'):
    text = ' '.join(text.split())  # names are saved with single spaces
    query = Q(**{f'{prefix}full_name__icontains': text})
    if phone := clean_phone(text):
        query |= Q(**{f'{prefix}phone__contains': phone})
    code = text.upper().removeprefix('C')
    if code.isascii() and code.isdigit() and len(code) < 12:
        query |= Q(**{f'{prefix}id': int(code)})
    return query


# The student lists. Students, Levels, Test results, Payments and Classes all use this view.
class EnrollmentViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin,
                        mixins.UpdateModelMixin, viewsets.GenericViewSet):
    queryset = Enrollment.objects.select_related('student', 'payment__received_by')
    serializer_class = EnrollmentSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action not in ('list', 'levels'):
            return queryset
        params = self.request.query_params
        queryset = queryset.filter(intake=intake_from_query(self.request))
        # Each `if` below is one filter. For example ?building=1&level=3.
        if params.get('kind') in StudentKind.values:
            queryset = queryset.filter(kind=params['kind'])
        if params.get('stage') in Enrollment.STAGES:
            queryset = queryset.filter(Enrollment.STAGES[params['stage']])
        if params.get('building', '').isdigit():
            queryset = queryset.filter(building=params['building'])
        if params.get('school_class') == 'none':
            queryset = queryset.filter(school_class=None)
        elif params.get('school_class', '').isdigit():
            queryset = queryset.filter(school_class=params['school_class'])
        if params.get('level') == 'none':
            queryset = queryset.filter(level=None)
        elif params.get('level', '').isdigit():
            queryset = queryset.filter(level=params['level'])
        if search := params.get('search', '').strip():
            queryset = queryset.filter(student_search(search))
        return queryset

    @action(detail=False)
    def levels(self, request):
        """How many students are in each level. A null level means no level yet."""
        return Response(self.get_queryset().order_by().values('level').annotate(count=Count('id')))

    def create(self, request):
        serializer = ReturningEnrollmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(self.get_serializer(serializer.save()).data, status=status.HTTP_201_CREATED)

    @transaction.atomic
    def perform_update(self, serializer):
        # Same lock as pay(), so a building cannot change while its fee is being paid.
        locked = Enrollment.objects.select_for_update().get(pk=serializer.instance.pk)
        serializer.instance = locked
        if school_class := serializer.validated_data.get('school_class'):
            # Two staff filling the last place take turns.
            SchoolClass.objects.select_for_update().get(pk=school_class.pk)
        serializer.validate(serializer.validated_data)
        serializer.save()

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def pay(self, request, pk=None):
        enrollment = get_object_or_404(Enrollment.objects.select_for_update(), pk=pk)
        if enrollment.stage == 'waiting_test':
            raise ValidationError({'detail': 'Enter the test result and level before taking payment.'})
        if enrollment.stage == 'enrolled':
            raise ValidationError({'detail': f'Already paid. Receipt {enrollment.payment.receipt_no}.'})
        # The amount always comes from the Fee table, never from the browser.
        fee = Fee.objects.filter(building=enrollment.building_id, kind=enrollment.kind).first()
        if not fee:
            raise ValidationError({'detail': f'No {enrollment.get_kind_display().lower()} fee is set '
                                             f'for {enrollment.building}. Add it in Setup.'})
        # The cashier confirms a total on screen. Refuse if the fee changed since then.
        if str(request.data.get('total')) != str(fee.tuition + fee.book):
            raise ValidationError({'detail': 'The fee has changed. Reload the page and check the amount.'})
        Payment.objects.create(enrollment=enrollment, tuition=fee.tuition, book=fee.book,
                               received_by=request.user)
        return Response(self.get_serializer(self.get_object()).data, status=status.HTTP_201_CREATED)
