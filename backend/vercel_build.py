# Vercel runs this each time it puts a new version online. You do not need to run it yourself.
# It makes the database and tables. The first time, it also makes a login and adds made-up students.

import os

import django
import pymysql
from django.conf import settings
from django.core.management import call_command

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')


def create_database():
    db = settings.DATABASES['default']
    connection = pymysql.connect(host=db['HOST'], port=int(db['PORT']), user=db['USER'], password=db['PASSWORD'],
                                 ssl=db['OPTIONS']['ssl'])
    with connection, connection.cursor() as cursor:
        # This COLLATE makes search ignore capital letters, as MySQL does. TiDB does not do it by itself.
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{db['NAME']}` "
                       'CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci')


def create_first_login():
    from django.contrib.auth import get_user_model
    from django.contrib.auth.password_validation import validate_password
    from school.models import Intake, Student

    users = get_user_model().objects
    if users.filter(is_staff=True).exists():
        return
    username, password = os.environ.get('ADMIN_USERNAME'), os.environ.get('ADMIN_PASSWORD')
    if not username or not password:
        raise SystemExit('Add ADMIN_USERNAME and ADMIN_PASSWORD in Vercel, then deploy again.')
    validate_password(password)
    users.create_superuser(username, password=password)
    print('The first login was made.')
    if not Intake.objects.exists() and not Student.objects.exists():
        call_command('seed_demo')


# A preview (a branch that is not in main yet) must not change the tables of the real test website.
if os.environ.get('VERCEL_ENV') == 'production':
    django.setup()
    create_database()
    call_command('migrate', interactive=False)
    call_command('createcachetable')
    create_first_login()
else:
    print('This is a preview, so the database was not changed.')
