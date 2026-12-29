from django.db import migrations


def rename(apps, schema_editor):
    Level = apps.get_model('school', 'Level')
    if not Level.objects.filter(name='Pre0').exists():
        Level.objects.filter(name='Pro0').update(name='Pre0')


class Migration(migrations.Migration):
    dependencies = [('school', '0005_teacher_monthly_salary')]
    operations = [migrations.RunPython(rename, migrations.RunPython.noop)]
