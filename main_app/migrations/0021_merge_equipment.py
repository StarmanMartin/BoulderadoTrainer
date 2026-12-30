from django.db import migrations

# (old name, name in Exercise.json, German name)
MERGE = [
    ('Trainingsboard', 'Fingerboard', 'Griffbrett'),
    ('Ab Wheel', 'Ab wheel', 'Bauchroller'),
]


def merge_equipment(apps, schema_editor):
    """
    The same equipment under two names: who selected the old one did not get the exercises of the new one. Keeps the
    selection of the users and the image.
    """
    SportsEquipment = apps.get_model('main_app', 'SportsEquipment')
    UserSettings = apps.get_model('main_app', 'UserSettings')
    Exercise = apps.get_model('main_app', 'Exercise')
    for old_name, new_name, name_de in MERGE:
        for old in SportsEquipment.objects.filter(name_en=old_name, weight=None):
            new = SportsEquipment.objects.filter(name_en=new_name, weight=None).exclude(pk=old.pk).order_by('pk').first()
            if new is None:
                old.name_en, old.name_de = new_name, name_de
                old.save()
                continue
            for model in (UserSettings, Exercise):
                for obj in model.objects.filter(equipment=old):
                    obj.equipment.add(new)
            if old.image and not new.image:
                new.image = old.image
                new.save()
            old.delete()


class Migration(migrations.Migration):

    dependencies = [
        ('main_app', '0020_workout_progress'),
    ]

    operations = [
        migrations.RunPython(merge_equipment, migrations.RunPython.noop),
    ]
