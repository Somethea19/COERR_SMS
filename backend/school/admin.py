# ADMIN: what the boss and admin can see and correct at /admin/.
# A new table in models.py must be added here to appear there.

from django.contrib import admin

from .models import (
    Building, Enrollment, Fee, Intake, Level, Payment, SalaryPayment, SchoolClass, Student, Teacher,
)

admin.site.register([Building, Level, Fee, Intake, Teacher, SchoolClass])


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['code', 'full_name', 'phone']
    search_fields = ['full_name', 'phone']


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ['student', 'intake', 'kind', 'building', 'level']
    list_filter = ['intake', 'kind', 'building']
    search_fields = ['student__full_name']
    raw_id_fields = ['student']


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['receipt_no', 'enrollment', 'tuition', 'book', 'paid_at', 'received_by']
    list_select_related = ['enrollment__student', 'enrollment__intake', 'received_by']
    search_fields = ['enrollment__student__full_name', 'enrollment__student__phone']
    raw_id_fields = ['enrollment']


@admin.register(SalaryPayment)
class SalaryPaymentAdmin(admin.ModelAdmin):
    list_display = ['teacher', 'month', 'amount', 'paid_at', 'paid_by']
