from django.contrib import admin
from django.urls import include, path

from school.views import admin_login

urlpatterns = [
    path('admin/login/', admin_login),  # must stay above admin/, because the first match wins
    path('admin/', admin.site.urls),
    path('api/', include('school.urls')),
]
