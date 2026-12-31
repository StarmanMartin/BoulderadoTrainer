from django.db import migrations


def normalize_kettlebell(apps, schema_editor):
    """Keep existing selections when the 10 kg bell moves to a numeric weight."""
    equipment = apps.get_model('main_app', 'SportsEquipment')
    for old in equipment.objects.filter(name_en='Kettlebell (10Kg)', weight=None):
        target = equipment.objects.filter(name_en='Kettlebell', weight=10).order_by('pk').first()
        if target is None:
            old.name_en = old.name_de = 'Kettlebell'
            old.weight = 10
            old.save()
            continue
        for model in ('UserSettings', 'Exercise'):
            for obj in apps.get_model('main_app', model).objects.filter(equipment=old):
                obj.equipment.add(target)
        if old.image and not target.image:
            target.image = old.image
            target.save()
        old.delete()


class Migration(migrations.Migration):
    dependencies = [('main_app', '0022_spontaneous_workout')]
    operations = [migrations.RunPython(normalize_kettlebell, migrations.RunPython.noop)]
