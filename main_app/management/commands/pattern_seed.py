import json
import os
import shutil

from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils.text import slugify

from main_app.models import SportsEquipment, WorkoutPattern, Exercise  # your models here

User = get_user_model()

FIXTURE_MEDIA = 'main_app/fixtures/media/exercises'


def find_exercise_image(name):
    """Return the illustration for `name`, or None if there isn't one.

    Never invents an image. A stretch with no artwork is left with an empty
    ImageField so it shows up as missing instead of silently rendering an
    unrelated picture.
    """
    slug = slugify(name)
    for candidate in (f'{slug}.png', f'{slug.replace("-", "_")}.png'):
        path = os.path.join(FIXTURE_MEDIA, candidate)
        if os.path.exists(path):
            return path
    return None


def fill_required_equipment():
    """Creates the equipment that Exercise.json refers to; existing equipment is not changed."""
    with open('main_app/fixtures/RequiredEquipment.json', encoding='utf-8') as f:
        for equipment in json.load(f):
            key = {'name_en': equipment['name_en'], 'weight': equipment['weight']}
            if not SportsEquipment.objects.filter(**key).exists():
                SportsEquipment.objects.create(**key, name_de=equipment['name_de'])


def fill_pattern():
    fill_required_equipment()
    call_command('loaddata', 'main_app/fixtures/Exercise.json')
    shutil.copytree('main_app/fixtures/media/exercises', 'media/exercises', dirs_exist_ok=True)

    for ex in Exercise.objects.all():
        ex.warm = (ex.points(exercise_type='maximum_strength') < 300 and ex.points('endurance') < 400)
        ex.save()

    missing_images = []

    for name in missing_images:
        print(f'pattern_seed: no illustration found for "{name}" - saved without an image')

    main_patern = [
        (["1"] * 8, ["1"] * 3),
        (["1"] * 8, ["1"] * 4),
        (["1"] * 4, ["1", "2", "3", "1", "2", "3"]),
        (["1"] * 4, ["2", "2", "3", "4", "4"]),
    ]

    for i, (p, r) in enumerate(main_patern):
        p, c = WorkoutPattern.objects.get_or_create(pattern=','.join(p), repetition=','.join(r))
        p.main = True
        p.save()

    warm_cool_patern = [
        (["1"] * 9, ["1"]),
        (["1"] * 4, ["1"] * 4),
        (["1"] * 6, ["1", "2", "3"]),
        (["1"] * 4, ["2", "2", "3", "4", "4"]),
    ]

    for i, (p, r) in enumerate(warm_cool_patern):
        p, c = WorkoutPattern.objects.get_or_create(pattern=','.join(p), repetition=','.join(r))
        p.warm = True
        p.cool = True
        p.save()


class Command(BaseCommand):
    help = "Seeds the database with initial data"

    def handle(self, *args, **options):
        fill_pattern()
