import os
import shutil

from django.core.management.base import BaseCommand
from django.core.management import call_command
from io import StringIO


class Command(BaseCommand):
    help = "Create seed from existing db"

    def handle(self, *args, **options):

        # Capture dumpdata output in memory
        out = StringIO()
        call_command('dumpdata', 'main_app.Exercise', indent=2, stdout=out)

        # Get JSON as a string
        json_data = out.getvalue()

        os.makedirs('main_app/fixtures/media', exist_ok=True)
        with open('main_app/fixtures/Exercise.json', 'w+', encoding='utf-8') as f:
            f.write(json_data)

        shutil.copytree('media/exercises', 'main_app/fixtures/media/exercises', dirs_exist_ok=True)
