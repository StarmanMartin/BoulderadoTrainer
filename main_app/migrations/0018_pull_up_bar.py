from django.db import migrations


def require_pull_up_bar(apps, schema_editor):
    """Databases without exercises get the equipment from pattern_seed."""
    Exercise = apps.get_model('main_app', 'Exercise')
    SportsEquipment = apps.get_model('main_app', 'SportsEquipment')
    pull_up = Exercise.objects.filter(name_en='Pull-up (Bar)').first()
    if pull_up is None or pull_up.equipment.exists():
        return
    bar = SportsEquipment.objects.filter(name_en='Pull-up bar', weight=None).first()
    if bar is None:
        bar = SportsEquipment.objects.create(name_en='Pull-up bar', name_de='Klimmzugstange')
    pull_up.equipment.add(bar)


class Migration(migrations.Migration):

    dependencies = [
        ('main_app', '0017_workoutlog'),
    ]

    operations = [
        migrations.RunPython(require_pull_up_bar, migrations.RunPython.noop),
    ]
