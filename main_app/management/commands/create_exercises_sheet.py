import math

from django.core.management import BaseCommand

from main_app.models import WorkoutPattern, MAX_POINTS, Exercise
from main_app.options import UIAA_GRADES


class Command(BaseCommand):
    help = "Generates an excel file to analyses the exercises and pattern"

    def _single_pattern_shhet(self, wp):
        for idx, grade in enumerate(UIAA_GRADES):
            points_climb = math.ceil(MAX_POINTS * (idx + 1) / len(UIAA_GRADES))
            np = wp.get_normalized_pattern(points_climb)
            np_min = min(*np)
            np_max = max(*np)
            mid_intensity_factor = math.floor(((idx+1)/len(UIAA_GRADES) ) * 10)
            min_intensity, max_intensity = max(0, mid_intensity_factor - 1), min(11, mid_intensity_factor + 2)
            all_e = Exercise.objects.filter(intensity_factor__gt=min_intensity, intensity_factor__lt=max_intensity,
                                            e_type__in=['r', 's'], main=True)
            for e in all_e:
                amount_min = math.ceil(np_min / e.points())
                amount_max = math.ceil(np_max / e.points())
                print(f"{grade} -- {e.name_de} -> {amount_min} - {amount_max} {e.e_type}")

    def handle(self, *args, **options):
        for wp in WorkoutPattern.objects.filter(main=True):
            self._single_pattern(wp)