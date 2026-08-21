from django.core.management.base import BaseCommand

from main_app.models import ExercisePlan


class Command(BaseCommand):
    help = "Create seed from existing db"

    def handle(self, *args, **options):
        ExercisePlan.objects.all().delete()