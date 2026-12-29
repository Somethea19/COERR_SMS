from django.db import migrations


def add_buildings(apps, schema_editor):
    Building = apps.get_model('school', 'Building')
    for number in (1, 2, 3):
        Building.objects.get_or_create(name=f'Building {number}')


class Migration(migrations.Migration):
    dependencies = [('school', '0001_initial')]
    operations = [migrations.RunPython(add_buildings, migrations.RunPython.noop)]
