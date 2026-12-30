import json
import os
import shutil

from django.core.management.base import BaseCommand
from django.core.management import call_command
from io import StringIO

from main_app.models import SportsEquipment


class Command(BaseCommand):
    help = "Create seed from existing db"

    def handle(self, *args, **options):

        # Capture dumpdata output in memory
        out = StringIO()
        call_command('dumpdata', 'main_app.Exercise', indent=2, use_natural_foreign_keys=True, stdout=out)

        # Get JSON as a string
        json_data = out.getvalue()

        os.makedirs('main_app/fixtures/media', exist_ok=True)
        with open('main_app/fixtures/Exercise.json', 'w+', encoding='utf-8') as f:
            f.write(json_data)

        required = SportsEquipment.objects.filter(exercise__isnull=False).distinct().order_by('name_en', 'weight')
        with open('main_app/fixtures/RequiredEquipment.json', 'w+', encoding='utf-8') as f:
            json.dump(list(required.values('name_en', 'name_de', 'weight')), f, indent=2, ensure_ascii=False)
            f.write('\n')

        shutil.copytree('media/exercises', 'main_app/fixtures/media/exercises', dirs_exist_ok=True)
