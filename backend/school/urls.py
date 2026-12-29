# URLS: connect each address to a view in views.py.
# All of them start with /api/ (see config/urls.py). For example 'teachers' is /api/teachers/.

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.include_root_view = False
router.register('buildings', views.BuildingViewSet)
router.register('levels', views.LevelViewSet)
router.register('fees', views.FeeViewSet)
router.register('intakes', views.IntakeViewSet)
router.register('teachers', views.TeacherViewSet)
router.register('classes', views.SchoolClassViewSet)
router.register('salaries', views.SalaryViewSet)
router.register('students', views.StudentViewSet)
router.register('enrollments', views.EnrollmentViewSet)

urlpatterns = [
    path('info/', views.InfoView.as_view()),
    path('register/', views.RegisterView.as_view()),
    path('auth/me/', views.MeView.as_view()),
    path('auth/login/', views.LoginView.as_view()),
    path('auth/logout/', views.LogoutView.as_view()),
    path('returning-students/', views.ReturningStudentsView.as_view()),
    path('', include(router.urls)),
]
