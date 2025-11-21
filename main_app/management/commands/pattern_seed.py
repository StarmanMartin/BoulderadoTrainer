import shutil

from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from main_app.models import WorkoutPattern  # your models here

User = get_user_model()


def fill_pattern():
    call_command('loaddata', 'main_app/fixtures/Exercise.json')
    shutil.copytree('main_app/fixtures/media/exercises', 'media/exercises', dirs_exist_ok=True)

    gym_names = [
        (["1"] * 8, ["1"] *3),
        (["1"] * 8, ["1"] *4),
        (["1"] * 4, ["1", "2", "3", "1", "2", "3"]),
        (["1"] * 4, ["2", "2", "3", "4", "4"]),
    ]

    for i, (p, r) in enumerate(gym_names):
        WorkoutPattern.objects.get_or_create(pattern=','.join(p), repetition=','.join(r))


class Command(BaseCommand):
    help = "Seeds the database with initial data"

    def handle(self, *args, **options):
        fill_pattern()

