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

        # The equipment goes first, so that the fixture can be loaded on its own. Without pk (see
        # SportsEquipment.natural_key) and image: equipment images are not part of the fixtures.
        required = SportsEquipment.objects.filter(exercise__isnull=False).distinct().order_by('name_en', 'weight')
        equipment = [{'model': 'main_app.sportsequipment', 'fields': fields}
                     for fields in required.values('name_en', 'name_de', 'weight')]

        os.makedirs('main_app/fixtures/media', exist_ok=True)
        with open('main_app/fixtures/Exercise.json', 'w+', encoding='utf-8') as f:
            # One object after the other, like dumpdata.
            objects = [json.dumps(obj, indent=2, ensure_ascii=False) for obj in equipment + json.loads(out.getvalue())]
            f.write('[\n' + ',\n'.join(objects) + '\n]\n')

        shutil.copytree('media/exercises', 'main_app/fixtures/media/exercises', dirs_exist_ok=True)

        call_command('dumpdata', 'main_app.ClimbingExercises', indent=2,
                     output='main_app/fixtures/ClimbingExercises.json')
        if os.path.isdir('media/climbing_exercises'):
            shutil.copytree('media/climbing_exercises', 'main_app/fixtures/media/climbing_exercises',
                            dirs_exist_ok=True)
