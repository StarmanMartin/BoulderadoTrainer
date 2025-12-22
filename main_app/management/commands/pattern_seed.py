import os
import re
import shutil

from django.core.files import File
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

from main_app.management.commands.utils.strtchings import all_stretches
from main_app.models import WorkoutPattern, Exercise  # your models here

User = get_user_model()


def fill_pattern():
    call_command('loaddata', 'main_app/fixtures/Exercise.json')
    shutil.copytree('main_app/fixtures/media/exercises', 'media/exercises', dirs_exist_ok=True)

    for ex in Exercise.objects.all():
        ex.cool = False
        ex.warm = (ex.points(exercise_type='maximum_strength') < 300 and ex.points('endurance') < 400)
        ex.save()

    for str_ex in all_stretches['stretches']:
        try:
            ex = Exercise.objects.get(name=str_ex['name'])
        except Exercise.DoesNotExist:
            ex = Exercise(name=str_ex['name'])
            img_name = re.sub(r'\W', '_', str_ex['name'].lower()) + '.png'
            img_path = f'main_app/fixtures/media/exercises/{img_name}'
            if not os.path.exists(img_path):
                shutil.copy('main_app/fixtures/media/exercises/Jim.png', img_path)
            with open(img_path, "rb") as f:
                ex.image.save(img_name, File(f), save=False)

            for i, desc in enumerate(str_ex['instructions']):
                str_ex['instructions'][i] = f"{i + 1}) {str_ex['instructions'][i]}"

            ex.help_text = "\n".join(str_ex['instructions'])
            ex.strain_arms = str_ex['arm']
            ex.strain_legs = str_ex['leg']
            ex.strain_core = str_ex['core']
            ex.endurance_to_maximum_strength = 0
            ex.intensity_factor = 1
            ex.e_type = 's'
        ex.warm = False
        ex.cool = True
        ex.main = False
        ex.save()

    gym_names = [
        (["1"] * 8, ["1"] * 3),
        (["1"] * 8, ["1"] * 4),
        (["1"] * 4, ["1", "2", "3", "1", "2", "3"]),
        (["1"] * 4, ["2", "2", "3", "4", "4"]),
    ]

    for i, (p, r) in enumerate(gym_names):
        p, c = WorkoutPattern.objects.get_or_create(pattern=','.join(p), repetition=','.join(r))
        p.warm = False
        p.cool = False
        p.main = True
        p.save()

    gym_names = [
        (["1"] * 9, ["1"]),
        (["1"] * 4, ["1"] * 4),
        (["1"] * 6, ["1", "2", "3"]),
        (["1"] * 4, ["2", "2", "3", "4", "4"]),
    ]

    for i, (p, r) in enumerate(gym_names):
        p, c = WorkoutPattern.objects.get_or_create(pattern=','.join(p), repetition=','.join(r))
        p.warm = True
        p.cool = True
        p.main = False
        p.save()


class Command(BaseCommand):
    help = "Seeds the database with initial data"

    def handle(self, *args, **options):
        fill_pattern()
