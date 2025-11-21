import math
from datetime import datetime, date, timedelta
from typing import Literal, Optional

from django.conf import Settings, settings
from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.core.exceptions import ObjectDoesNotExist
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from sdc_core.sdc_extentions.models import SdcModel
from sdc_core.sdc_extentions.forms import AbstractSearchForm
from django.template.loader import render_to_string
from sdc_core.sdc_extentions.search import handle_search_form
from django.db import models
from django.utils.translation import gettext_lazy as _
from sdc_user.models import SdcUser as AbstractSdcUser

MAX_POINTS = 220000


# Create your models here.#


class Gym(models.Model, SdcModel):
    name = models.CharField(max_length=100)
    url = models.URLField()

    street = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100, blank=True, null=True)
    postal_code = models.CharField(max_length=20)
    country = models.CharField(max_length=100)

    boulder = models.BooleanField(default=True)
    climbing = models.BooleanField(default=True)
    training_area = models.BooleanField(default=True)

    scale_boulder = models.CharField(max_length=20,
                                     default='font',
                                     choices=(('color', 'Color'), ('numeric', 'Numeric'), ('name', 'Name'),
                                              ('font', 'Font Scale')))

    class SearchForm(AbstractSearchForm):
        """A default search form used in the list view. You can delete it if you dont need it"""
        CHOICES = (("id", "Id"),)
        PLACEHOLDER = ""
        DEFAULT_CHOICES = CHOICES[0][0]
        SEARCH_FIELDS = ("id",)

    class _SdcMeta:
        """Meta data information needed to manage all SDC operations."""
        edit_form = "main_app.forms.GymForm"
        create_form = "main_app.forms.GymForm"
        html_list_template = "main_app/models/Gym/Gym_list.html"
        html_detail_template = "main_app/models/Gym/Gym_details.html"
        html_select_template = "main_app/models/Gym/Gym_search_select.html"

    @classmethod
    def render(cls, template_name, context=None, request=None, using=None):
        if template_name == cls.SdcMeta.html_list_template:
            sf = cls.SearchForm(data=context.get("filter", {}))
            context = context | handle_search_form(context["instances"], sf, range=10)
        return render_to_string(template_name=template_name, context=context, request=request, using=using)

    @classmethod
    def is_authorised(cls, user, action, obj):
        return True

    @classmethod
    def get_queryset(cls, user, action, obj):
        return cls.objects.all()


class SdcUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("The Email field must be set")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save()
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault('account_number', '1111')
        extra_fields.setdefault("is_superuser", True)
        return self.create_user(email, password, **extra_fields)


FONT_GRADES = ["3", "4", "4+", "5A", "5A+", "5B", "5B+", "5C", "5C+", "6A", "6A+", "6B", "6B+", "6C", "6C+", "7A",
               "7A+", "7B", "7B+", "7C", "7C+", "8A", "8A+", "8B", "8B+", "8C", "8C+", "9A"]
FONT_GRADES_CHOICES = [
                          (-1, _("I don`t boulder")),
                      ] + [(i, v) for i, v in enumerate(FONT_GRADES)]

UIAA_GRADES = ["I", "II", "III", "IV-", "IV", "IV+", "V-", "V", "V+", "VI-", "VI", "VI+", "VII-", "VII", "VII+",
               "VIII-", "VIII", "VIII+", "IX-", "IX", "IX+", "X-", "X", "X+", "XI-", "XI", "XI+", "XII-", "XII", "XII+"]

UIAA_GRADES_CHOICES = [
                          (-1, _("I don`t climb")),
                      ] + [(i, v) for i, v in enumerate(UIAA_GRADES)]


class SdcUser(AbstractBaseUser, PermissionsMixin, SdcModel):
    email = models.EmailField(unique=True)
    account_number = models.CharField(max_length=20)

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_confirmed = models.BooleanField(default=False)
    is_email_confirmed = models.BooleanField(default=False)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    main_gym = models.ForeignKey(Gym, null=True, on_delete=models.CASCADE)

    objects = SdcUserManager()

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new and self.pk is not None:
            UserSettings.objects.get_or_create(user=self)

    class Meta:
        unique_together = ("account_number", "main_gym")

    class SearchForm(AbstractSearchForm):
        """A default search form used in the list view. You can delete it if you dont need it"""
        CHOICES = (("id", "Id"),)
        PLACEHOLDER = ""
        DEFAULT_CHOICES = CHOICES[0][0]
        SEARCH_FIELDS = ("id",)

    class _SdcMeta(AbstractSdcUser.SdcMeta):
        """Meta data information needed to manage all SDC operations."""
        edit_form = "main_app.forms.SdcUserChangeForm"
        create_form = "main_app.forms.SdcUserCreationForm"

    @classmethod
    def render(cls, template_name, context=None, request=None, using=None):
        if template_name == cls.SdcMeta.html_list_template:
            sf = cls.SearchForm(data=context.get("filter", {}))
            context = context | handle_search_form(context["instances"], sf, range=10)
        return render_to_string(template_name=template_name, context=context, request=request, using=using)

    @classmethod
    def is_authorised(cls, user, action, obj):
        return True

    @classmethod
    def get_queryset(cls, user, action, obj):
        return cls.objects.all()


TIME_CHOICES = (
    ("no", _("No time!")),
    ("home", _("Training at home")),
    ("gym", _("Boulder or Climbing at the gym")),
    ("outdoor", _("Boulder or Climbing outdoor")),
)


class SportsEquipment(models.Model, SdcModel):
    name = models.CharField(_("Name of equipment"), max_length=255)
    addition = models.CharField(_("Additional info (weight, size, etc.)"), null=True, blank=True, max_length=255)
    image = models.ImageField(upload_to="equipment/", null=True, blank=True)

    def full_name(self):
        if self.addition is not None:
            return f'${self.name} {self.addition}'
        return self.name

    class SearchForm(AbstractSearchForm):
        """A default search form used in the list view. You can delete it if you dont need it"""
        CHOICES = (("id", "Id"),)
        PLACEHOLDER = ""
        DEFAULT_CHOICES = CHOICES[0][0]
        SEARCH_FIELDS = ("id",)

    class _SdcMeta:
        """Meta data information needed to manage all SDC operations."""
        edit_form = "main_app.forms.SportsEquipmentForm"
        create_form = "main_app.forms.SportsEquipmentForm"
        html_list_template = "main_app/models/SportsEquipment/SportsEquipment_list.html"
        html_detail_template = "main_app/models/SportsEquipment/SportsEquipment_details.html"

    @classmethod
    def render(cls, template_name, context=None, request=None, using=None):
        if template_name == cls.SdcMeta.html_list_template:
            sf = cls.SearchForm(data=context.get("filter", {}))
            context = context | handle_search_form(context["instances"], sf, range=10)
        return render_to_string(template_name=template_name, context=context, request=request, using=using)

    @classmethod
    def is_authorised(cls, user, action, obj):
        return True

    @classmethod
    def get_queryset(cls, user, action, obj):
        return cls.objects.all()


class WorkoutGroup(models.Model, SdcModel):
    class SearchForm(AbstractSearchForm):
        """A default search form used in the list view. You can delete it if you dont need it"""
        CHOICES = (("id", "Id"),)
        PLACEHOLDER = ""
        DEFAULT_CHOICES = CHOICES[0][0]
        SEARCH_FIELDS = ("id",)

    class _SdcMeta:
        """Meta data information needed to manage all SDC operations."""
        edit_form = "main_app.forms.WorkoutGroupForm"
        create_form = "main_app.forms.WorkoutGroupForm"
        html_select_template = "main_app/models/WorkoutGroup/WorkoutGroup_search_select.html"
        html_list_template = "main_app/models/WorkoutGroup/WorkoutGroup_list.html"
        html_detail_template = "main_app/models/WorkoutGroup/WorkoutGroup_details.html"

    @property
    def all_user(self):
        return self.user_settings.values_list('user__email', flat=True)

    @classmethod
    def render(cls, template_name, context=None, request=None, using=None):
        if template_name == cls.SdcMeta.html_list_template:
            sf = cls.SearchForm(data=context.get("filter", {}))
            context = context | handle_search_form(context["instances"], sf, range=10)
        return render_to_string(template_name=template_name, context=context, request=request, using=using)

    @classmethod
    def is_authorised(cls, user, action, obj):
        return True

    @classmethod
    def get_queryset(cls, user, action, obj):
        return cls.objects.all()


class UserSettings(models.Model, SdcModel):
    user = models.OneToOneField(SdcUser, null=True, on_delete=models.CASCADE, related_name='settings')
    gyms = models.ManyToManyField(Gym, blank=True, related_name="guests")
    equipment = models.ManyToManyField(SportsEquipment, blank=True, related_name="guests")
    bouldering_grade = models.IntegerField(_('Your Project boulder grade'), choices=FONT_GRADES_CHOICES, default=3)
    climbing_grade = models.IntegerField(_('Your Project climbing grade'), choices=UIAA_GRADES_CHOICES, default=3)
    monday = models.CharField(_('Monday'), choices=TIME_CHOICES, max_length=7, default='no')
    tuesday = models.CharField(_('Tuesday'), choices=TIME_CHOICES, max_length=7, default='no')
    wednesday = models.CharField(_('Wednesday'), choices=TIME_CHOICES, max_length=7, default='no')
    thursday = models.CharField(_('Thursday'), choices=TIME_CHOICES, max_length=7, default='no')
    friday = models.CharField(_('Friday'), choices=TIME_CHOICES, max_length=7, default='no')
    saturday = models.CharField(_('Saturday'), choices=TIME_CHOICES, max_length=7, default='no')
    sunday = models.CharField(_('Sunday'), choices=TIME_CHOICES, max_length=7, default='no')

    workout_plan = models.CharField(default="", null=True, blank=True, max_length=7)
    workout_points = models.IntegerField(default=0, null=True, blank=True)

    def calculate_points(self):
        points_boulder = MAX_POINTS * math.ceil(10 * (self.bouldering_grade + 1) / len(FONT_GRADES))
        points_climb = MAX_POINTS * math.ceil(10 * (self.climbing_grade + 1) / len(UIAA_GRADES))

        self.workout_points = int(max(points_boulder, points_climb) // 10)

    def organize_week(self):
        my_week = [self.monday, self.tuesday, self.wednesday, self.thursday, self.friday, self.saturday,
                   self.sunday] * 2
        gym_idx = [i for i, x in enumerate(my_week[:7]) if x == 'gym']

        if len(gym_idx) == 0:
            home_idx = [[i for i, x in enumerate(my_week[:7]) if x == 'home']]
        else:
            t_gym_idx = gym_idx * 2
            home_idx = []
            for gym_idx_idx in range(len(gym_idx)):
                s_i, e_i = t_gym_idx[gym_idx_idx], t_gym_idx[gym_idx_idx + 1]
                if e_i <= s_i:
                    e_i += 7
                home_idx.append([(i + s_i) % 7 for i, x in enumerate(my_week[s_i:e_i]) if x == 'home'])
        workout_plan = ['_'] * 7
        boulder_workout = '+'
        for i in gym_idx:
            workout_plan[i] = boulder_workout
            boulder_workout = '-' if boulder_workout == '+' else '+'

        for hi in home_idx:
            if len(hi) == 1:
                workout_plan[hi[0]] = 'a'
            else:
                for iterate_idx, i in enumerate(hi.__reversed__()):
                    workout_plan[i] = 'e' if (iterate_idx % 2) == 0 else 's'
        factor_decreaser = 0.2 * (sum(len(sublist) for sublist in home_idx) + len(gym_idx))

        factor = max(0.8, 1 / (1 + factor_decreaser))
        self.workout_plan = f"{factor}:{','.join(workout_plan)}"

    def plan_day(self, for_day=None):
        today = timezone.now()
        if not self.workout_plan:
            self.organize_week()
        if not self.workout_points:
            self.calculate_points()
        if isinstance(for_day, date):
            day = for_day.weekday()
        elif isinstance(for_day, int):
            day = for_day
            day_dif = (7 + day - today.weekday()) % 7
            for_day = today + timedelta(days=day_dif)
        else:
            day = today.weekday()
            for_day = today
        [factor, plan] = self.workout_plan.split(':')
        workout_type = plan.split(',')[day]
        points = int(self.workout_points * float(factor))
        ep_obj = ExercisePlan.objects.create(user=self.user, days=day, planed_date=for_day, start_time=None)
        if workout_type in ['e', 's']:
            strain_order = ['a', 'l', 'c']
            try:
                last_plan = ExercisePlan.objects.filter(day_plan__strain__in=strain_order, user=self.user).latest(
                    'start_time')
                last_strain = last_plan.day_plan.first().strain
            except ObjectDoesNotExist:
                last_strain = 'c'
            # ('a', 'Arms'), ('l', 'Legs'), ('c', 'Core')

            strain_idx = strain_order.index(last_strain)
            next_strain = strain_order[(strain_idx + 1) % len(strain_order)]
            new_day = ExerciseDay.objects.create(e_type=workout_type, strain=next_strain, plan=ep_obj)
            new_day.new_set(self, points)
        pass

    class SearchForm(AbstractSearchForm):
        """A default search form used in the list view. You can delete it if you dont need it"""
        CHOICES = (("id", "Id"),)
        PLACEHOLDER = ""
        DEFAULT_CHOICES = CHOICES[0][0]
        SEARCH_FIELDS = ("id",)

    class _SdcMeta:
        """Meta data information needed to manage all SDC operations."""
        edit_form = "main_app.forms.UserSettingsForm"
        create_form = "main_app.forms.UserSettingsForm"
        html_list_template = "main_app/models/UserSettings/UserSettings_list.html"
        html_detail_template = "main_app/models/UserSettings/UserSettings_details.html"

    @classmethod
    def render(cls, template_name, context=None, request=None, using=None):
        if template_name == cls.SdcMeta.html_list_template:
            sf = cls.SearchForm(data=context.get("filter", {}))
            context = context | handle_search_form(context["instances"], sf, range=10)
        return render_to_string(template_name=template_name, context=context, request=request, using=using)

    @classmethod
    def is_authorised(cls, user, action, obj):
        return True

    @classmethod
    def get_queryset(cls, user, action, obj):
        return cls.objects.all()


class ExercisePlan(models.Model, SdcModel):
    user = models.ForeignKey(SdcUser, on_delete=models.CASCADE)
    days = models.IntegerField()
    planed_date = models.DateField()
    start_time = models.DateTimeField(default=None, null=True, blank=True)

    class SearchForm(AbstractSearchForm):
        """A default search form used in the list view. You can delete it if you dont need it"""
        CHOICES = (("id", "Id"),)
        PLACEHOLDER = ""
        DEFAULT_CHOICES = CHOICES[0][0]
        SEARCH_FIELDS = ("id",)

    class _SdcMeta:
        """Meta data information needed to manage all SDC operations."""
        edit_form = "main_app.forms.ExercisePlanForm"
        create_form = "main_app.forms.ExercisePlanForm"
        html_list_template = "main_app/models/ExercisePlan/ExercisePlan_list.html"
        html_detail_template = "main_app/models/ExercisePlan/ExercisePlan_details.html"

    @classmethod
    def render(cls, template_name, context=None, request=None, using=None):
        if template_name == cls.SdcMeta.html_list_template:
            sf = cls.SearchForm(data=context.get("filter", {}))
            context = context | handle_search_form(context["instances"], sf, range=10)
        return render_to_string(template_name=template_name, context=context, request=request, using=using)

    @classmethod
    def is_authorised(cls, user, action, obj):
        return True

    @classmethod
    def get_queryset(cls, user, action, obj):
        return cls.objects.all()


class Exercise(models.Model, SdcModel):
    name = models.CharField(_('Name'), max_length=255)
    help_text = models.TextField(_('Help text'), default='', blank=True)
    equipment = models.ManyToManyField(SportsEquipment, blank=True)
    image = models.ImageField(_('Image'), upload_to="exercises/", null=True, blank=True)
    strain_arms = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(10)])
    strain_legs = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(10)])
    strain_core = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(10)])
    endurance_to_maximum_strength = models.IntegerField(help_text=_(
        'The ratio given here indicates whether an exercise is purely for endurance or only for maximum strength. A ratio of 0 means the exercise is purely for endurance, while a ratio of 10 means the exercise is only for maximum strength.'),
        validators=[MinValueValidator(0), MaxValueValidator(10)])
    intensity_factor = models.IntegerField(
        help_text=_('It is a number between 1 and 10. It indicates the intensity of the exercise.'),
        validators=[MinValueValidator(1), MaxValueValidator(10)])
    e_type = models.CharField(_('Type of how the exercise is execute'),
                              choices=(('s', _('per Second')), ('r', 'Repetition'), ('g', _('Gym')),
                                       ('o', _('Outdoor'))),
                              default='r', max_length=2)

    def points(self, exercise_type: Optional[Literal['endurance', 'maximum_strength']] = None,
               strain: Optional[Literal['arms', 'legs', 'core']] = None):
        points = 100 * self.intensity_factor
        if exercise_type == 'endurance':
            points *= (10 - self.endurance_to_maximum_strength) / 10
        if exercise_type == 'maximum_strength':
            points *= self.endurance_to_maximum_strength / 10

        if strain is not None:
            total_strain = self.strain_arms + self.strain_legs + self.strain_core
            if strain == 'arms':
                points = self.strain_arms * points / total_strain
            elif strain == 'legs':
                points = self.strain_legs * points / total_strain
            elif strain == 'core':
                points = self.strain_core * points / total_strain
        return math.ceil(points)

    class SearchForm(AbstractSearchForm):
        """A default search form used in the list view. You can delete it if you dont need it"""
        CHOICES = (("id", "Id"),)
        PLACEHOLDER = ""
        DEFAULT_CHOICES = CHOICES[0][0]
        SEARCH_FIELDS = ("id",)

    class _SdcMeta:
        """Meta data information needed to manage all SDC operations."""
        edit_form = "main_app.forms.ExerciseForm"
        create_form = "main_app.forms.ExerciseForm"
        html_list_template = "main_app/models/Exercise/Exercise_list.html"
        html_detail_template = "main_app/models/Exercise/Exercise_details.html"

    def save(self, *args, **kwargs):
        total_strain = self.strain_core + self.strain_legs + self.strain_arms
        super().save(*args, **kwargs)

    @classmethod
    def render(cls, template_name, context=None, request=None, using=None):
        if template_name == cls.SdcMeta.html_list_template:
            sf = cls.SearchForm(data=context.get("filter", {}))
            context = context | handle_search_form(context["instances"], sf, range=10)
        return render_to_string(template_name=template_name, context=context, request=request, using=using)

    @classmethod
    def is_authorised(cls, user, action, obj):
        return True

    @classmethod
    def get_queryset(cls, user, action, obj):
        return cls.objects.all()


class ExerciseDay(models.Model, SdcModel):
    e_type = models.CharField(max_length=2,
                              choices=[('e', 'Endurance'), ('m', 'Maximum strength'), ('g', 'Gym'), ('g+', 'Gym+')])
    strain = models.CharField(max_length=2, choices=[('a', 'Arms'), ('l', 'Legs'), ('c', 'Core')])
    workout_pattern = models.CharField(max_length=255, default="")
    plan = models.ForeignKey(ExercisePlan, on_delete=models.CASCADE, related_name="day_plan")

    class SearchForm(AbstractSearchForm):
        """A default search form used in the list view. You can delete it if you dont need it"""
        CHOICES = (("id", "Id"),)
        PLACEHOLDER = ""
        DEFAULT_CHOICES = CHOICES[0][0]
        SEARCH_FIELDS = ("id",)

    class _SdcMeta:
        """Meta data information needed to manage all SDC operations."""
        edit_form = "main_app.forms.ExerciseDayForm"
        create_form = "main_app.forms.ExerciseDayForm"
        html_list_template = "main_app/models/ExerciseDay/ExerciseDay_list.html"
        html_detail_template = "main_app/models/ExerciseDay/ExerciseDay_details.html"

    @classmethod
    def render(cls, template_name, context=None, request=None, using=None):
        if template_name == cls.SdcMeta.html_list_template:
            sf = cls.SearchForm(data=context.get("filter", {}))
            context = context | handle_search_form(context["instances"], sf, range=10)
        return render_to_string(template_name=template_name, context=context, request=request, using=using)

    @classmethod
    def is_authorised(cls, user, action, obj):
        return True

    @classmethod
    def get_queryset(cls, user, action, obj):
        return cls.objects.all()

    def new_set(self, user_settings: UserSettings, points):
        pattern = WorkoutPattern.objects.order_by("?").first()
        ExerciseSet.create_new(user_settings, self, pattern, points)


class ExerciseSet(models.Model, SdcModel):
    set_types = [('warm', _('Warmup')), ('cool', _('Cooldown')), ('main', _('Main'))]
    start_time = models.DateTimeField(null=True, blank=True)
    set_type = models.CharField(default='main', choices=set_types, max_length=5)
    day = models.ForeignKey(ExerciseDay, on_delete=models.CASCADE)

    class SearchForm(AbstractSearchForm):
        """A default search form used in the list view. You can delete it if you dont need it"""
        CHOICES = (("id", "Id"),)
        PLACEHOLDER = ""
        DEFAULT_CHOICES = CHOICES[0][0]
        SEARCH_FIELDS = ("id",)

    class _SdcMeta:
        """Meta data information needed to manage all SDC operations."""
        edit_form = "main_app.forms.ExerciseSetForm"
        create_form = "main_app.forms.ExerciseSetForm"
        html_list_template = "main_app/models/ExerciseSet/ExerciseSet_list.html"
        html_detail_template = "main_app/models/ExerciseSet/ExerciseSet_details.html"

    @classmethod
    def render(cls, template_name, context=None, request=None, using=None):
        if template_name == cls.SdcMeta.html_list_template:
            sf = cls.SearchForm(data=context.get("filter", {}))
            context = context | handle_search_form(context["instances"], sf, range=10)
        return render_to_string(template_name=template_name, context=context, request=request, using=using)

    @classmethod
    def is_authorised(cls, user, action, obj):
        return True

    @classmethod
    def get_queryset(cls, user, action, obj):
        return cls.objects.all()

    @classmethod
    def create_new(cls, user_settings: UserSettings, exercise_day: ExerciseDay, pattern: 'WorkoutPattern', points: int):
        np = pattern.get_normalized_pattern(points)
        current_state = max(user_settings.bouldering_grade / len(FONT_GRADES), user_settings.climbing_grade / len(UIAA_GRADES))
        mid_intensity_factor = math.floor((current_state * 10) + 0.5)
        min_intensity, max_intensity = max(0, mid_intensity_factor - 3), min(11, mid_intensity_factor + 3)

        all_e = Exercise.objects.filter(intensity_factor__gt=min_intensity, intensity_factor__lt=max_intensity)
        pass


class ExerciseElement(models.Model):
    exercise = models.ForeignKey(Exercise, on_delete=models.CASCADE)
    exerciseSet = models.ForeignKey(ExerciseSet, on_delete=models.CASCADE)
    mode = models.CharField(max_length=1, choices=(('t', _('Time')), ('r', _('Repetitions'))), default='t')
    amount = models.IntegerField(default=1)


class WorkoutPattern(models.Model):
    pattern = models.CharField(max_length=255)
    repetition = models.CharField(max_length=255, default="1")
    pause = models.IntegerField(default=100)

    class Meta:
        unique_together = ("pattern", "repetition")

    def get_normalized_pattern(self, points: int) -> list[int]:
        origen_pattern = [int(x) for x in self.pattern.split(',')]
        rep = [int(x) for x in self.repetition.split(',')]
        pattern = []
        for r_factor in rep:
            pattern += [x * r_factor for x in origen_pattern]
        total_factor = sum(pattern)

        return [round(x * points / total_factor) for x in pattern]
