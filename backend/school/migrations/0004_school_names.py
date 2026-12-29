from django.db import migrations

LEVELS = ['Pro0', 'Pre1A', *(f'{n}{part}' for n in range(1, 8) for part in 'AB'), '8', '9', '10', '11', '12']


def use_school_names(apps, schema_editor):
    Building = apps.get_model('school', 'Building')
    Level = apps.get_model('school', 'Level')
    # Only placeholder names are replaced. Names typed in by staff stay.
    for number in (1, 2, 3):
        if not Building.objects.filter(name=f'C{number}').exists():
            Building.objects.filter(name=f'Building {number}').update(name=f'C{number}')
    for order, name in enumerate(LEVELS, start=1):
        if not Level.objects.filter(name=name).exists():
            Level.objects.filter(name=f'Level {order}').update(name=name)
        Level.objects.update_or_create(name=name, defaults={'order': order})


class Migration(migrations.Migration):
    dependencies = [('school', '0003_teachers_and_classes')]
    operations = [migrations.RunPython(use_school_names, migrations.RunPython.noop)]
