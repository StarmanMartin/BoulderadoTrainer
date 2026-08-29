import math
import re

from django.core.management import BaseCommand
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
from openpyxl.utils import get_column_letter

from main_app.models import WorkoutPattern, MAX_POINTS, Exercise
from main_app.options import UIAA_GRADES

SET_TYPES = ('main', 'warm', 'cool')
INVALID_SHEET_CHARS = re.compile(r'[\[\]:*?/\\]')

GRADE_COL = 1
POINTS_COL = 2
MIN_SHARE_COL = 3
MAX_SHARE_COL = 4
FIRST_EXERCISE_COL = 5

HEAD_ROW = 2
SUB_HEAD_ROW = 3
FIRST_DATA_ROW = 4


class Command(BaseCommand):
    help = "Generates an excel file to analyses the exercises and pattern"

    def add_arguments(self, parser):
        parser.add_argument('-o', '--output', default='exercises_sheet.xlsx',
                            help='Path of the generated xlsx file (default: exercises_sheet.xlsx)')

    @staticmethod
    def _set_type(wp: WorkoutPattern):
        """The set type a pattern is used for. 'main' wins if several flags are set."""
        for set_type in SET_TYPES:
            if getattr(wp, set_type):
                return set_type
        return None

    @staticmethod
    def _points_for_grade(idx: int, set_type: str) -> int:
        """Same points a set gets in ExercisePlan.new_set() for a user of that grade."""
        if set_type == 'main':
            return math.ceil(MAX_POINTS * (idx + 1) / len(UIAA_GRADES))
        return MAX_POINTS // 5

    @staticmethod
    def _exercises_for_grade(idx: int, set_type: str):
        """Same pool Exercise.get_all() would return for a user of that grade."""
        exercises = Exercise.objects.filter(e_type__in=['r', 's'], **{set_type: True})
        if set_type == 'main':
            mid_intensity_factor = math.floor(((idx + 1) / len(UIAA_GRADES)) * 10 + 0.5)
            min_intensity, max_intensity = max(0, mid_intensity_factor - 2), min(11, mid_intensity_factor + 2)
            exercises = exercises.filter(intensity_factor__gt=min_intensity, intensity_factor__lt=max_intensity)
        return exercises.order_by('name_de', 'name_en')

    @staticmethod
    def _exercise_name(exercise: Exercise) -> str:
        return exercise.name_de or exercise.name_en

    def _sheet_title(self, wb: Workbook, wp: WorkoutPattern, set_type: str) -> str:
        title = INVALID_SHEET_CHARS.sub('-', f"{set_type} {wp.id} {wp.pattern}x{wp.repetition}")[:31]
        if title not in wb.sheetnames:
            return title
        for i in range(2, 100):
            suffix = f"_{i}"
            candidate = f"{title[:31 - len(suffix)]}{suffix}"
            if candidate not in wb.sheetnames:
                return candidate
        return title[:28] + '...'

    def _collect(self, wp: WorkoutPattern, set_type: str):
        """(rows, exercises) - one row per UIAA grade, exercises is the union over all grades."""
        rows = []
        exercises = {}
        for idx, grade in enumerate(UIAA_GRADES):
            points = self._points_for_grade(idx, set_type)
            normalized_pattern = wp.get_normalized_pattern(points)
            min_share, max_share = min(normalized_pattern), max(normalized_pattern)
            amounts = {}
            for exercise in self._exercises_for_grade(idx, set_type):
                exercises.setdefault(exercise.id, exercise)
                exercise_points = exercise.points()
                amounts[exercise.id] = (math.ceil(min_share / exercise_points),
                                        math.ceil(max_share / exercise_points))
            rows.append((grade, points, min_share, max_share, amounts))

        ordered = sorted(exercises.values(), key=lambda e: self._exercise_name(e).lower())
        return rows, ordered

    def _single_pattern_sheet(self, wb: Workbook, wp: WorkoutPattern, set_type: str):
        rows, exercises = self._collect(wp, set_type)
        ws = wb.create_sheet(self._sheet_title(wb, wp, set_type))

        ws.cell(row=1, column=GRADE_COL,
                value=(f"pattern: {wp.pattern} | repetition: {wp.repetition} | pause: {wp.pause} | "
                       f"set type: {set_type} | exercises per round: {wp.number_of_exercises}")).font = Font(bold=True)

        bold_center = {'font': Font(bold=True), 'alignment': Alignment(horizontal='center', vertical='center')}
        for col, label in ((GRADE_COL, 'UIAA'), (POINTS_COL, 'points'),
                           (MIN_SHARE_COL, 'min share'), (MAX_SHARE_COL, 'max share')):
            ws.merge_cells(start_row=HEAD_ROW, start_column=col, end_row=SUB_HEAD_ROW, end_column=col)
            cell = ws.cell(row=HEAD_ROW, column=col, value=label)
            cell.font, cell.alignment = bold_center['font'], bold_center['alignment']

        for i, exercise in enumerate(exercises):
            col = FIRST_EXERCISE_COL + i * 2
            ws.merge_cells(start_row=HEAD_ROW, start_column=col, end_row=HEAD_ROW, end_column=col + 1)
            cell = ws.cell(row=HEAD_ROW, column=col, value=self._exercise_name(exercise))
            cell.font, cell.alignment = bold_center['font'], bold_center['alignment']
            for offset, label in ((0, 'min'), (1, 'max')):
                cell = ws.cell(row=SUB_HEAD_ROW, column=col + offset, value=label)
                cell.font, cell.alignment = bold_center['font'], bold_center['alignment']
            ws.column_dimensions[get_column_letter(col)].width = max(6, min(len(self._exercise_name(exercise)), 20))

        for row_idx, (grade, points, min_share, max_share, amounts) in enumerate(rows, start=FIRST_DATA_ROW):
            ws.cell(row=row_idx, column=GRADE_COL, value=grade).font = Font(bold=True)
            ws.cell(row=row_idx, column=POINTS_COL, value=points)
            ws.cell(row=row_idx, column=MIN_SHARE_COL, value=min_share)
            ws.cell(row=row_idx, column=MAX_SHARE_COL, value=max_share)
            for i, exercise in enumerate(exercises):
                if exercise.id not in amounts:
                    continue
                amount_min, amount_max = amounts[exercise.id]
                col = FIRST_EXERCISE_COL + i * 2
                ws.cell(row=row_idx, column=col, value=amount_min)
                ws.cell(row=row_idx, column=col + 1, value=amount_max)

        ws.column_dimensions[get_column_letter(GRADE_COL)].width = 8
        for col in (POINTS_COL, MIN_SHARE_COL, MAX_SHARE_COL):
            ws.column_dimensions[get_column_letter(col)].width = 11
        ws.freeze_panes = ws.cell(row=FIRST_DATA_ROW, column=FIRST_EXERCISE_COL)

        return len(exercises)

    def handle(self, *args, **options):
        wb = Workbook()
        wb.remove(wb.active)

        patterns = WorkoutPattern.objects.all().order_by('id')
        if not patterns.exists():
            self.stdout.write(self.style.ERROR("No WorkoutPattern found - run ./manage.py pattern_seed first."))
            return

        for wp in patterns:
            set_type = self._set_type(wp)
            if set_type is None:
                self.stdout.write(self.style.WARNING(f"Skipping pattern {wp.id}: no set type flag set."))
                continue
            count = self._single_pattern_sheet(wb, wp, set_type)
            self.stdout.write(f"Pattern {wp.id} ({set_type}): {count} exercises")

        if not wb.sheetnames:
            self.stdout.write(self.style.ERROR("Nothing to write - no usable WorkoutPattern."))
            return

        output = options['output']
        wb.save(output)
        self.stdout.write(self.style.SUCCESS(f"Written {len(wb.sheetnames)} sheet(s) to {output}"))
