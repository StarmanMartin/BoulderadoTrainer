import math
import random
from datetime import date, timedelta
from typing import Literal, Optional

from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from django.utils.functional import cached_property
from sdc_core.sdc_extentions.models import SdcManager, SdcModel
from sdc_core.sdc_extentions.forms import AbstractSearchForm
from django.template.loader import render_to_string
from sdc_core.sdc_extentions.search import handle_search_form
from django.db import IntegrityError, models, transaction
from django.db.models.signals import pre_save
from django.dispatch import receiver
from django.utils.translation import gettext_lazy as _, get_language
from sdc_user.models import SdcUser as AbstractSdcUser, sdc_user_get_queryset, sdc_user_is_authorised

from main_app.options import AMOUNT_LIMITS, EXTRA_ROUNDS_LIMITS, MAX_TOTAL, MAX_WARM_COOL_ROUNDS, MIN_CANDIDATES, RATINGS_IN_A_ROW, WORKOUT_RATING, WORKOUT_SET_TYPE, WORKOUT_TYPE, STRAIN, TIME_CHOICES, FONT_GRADES, FONT_GRADES_CHOICES, UIAA_GRADES, UIAA_GRADES_CHOICES
from main_app.permissions import EDIT_ACTIONS, READ_ACTIONS, OwnerOnly, PublicReadOnly, SuperuserOnly

MAX_POINTS = 1000000


# Create your models here.#


class Gym(PublicReadOnly, models.Model, SdcModel):
    """
    A climbing or bouldering gym that users can choose as their gym.
    
    - `boulder`, `climbing` and `training_area` say what the gym offers; `scale_boulder` is how it grades its boulders.
      The workout planning does not use them.
    - A user has one main gym (`SdcUser.main_gym`) and any number of further gyms (`UserSettings.gyms`).
    - Everyone may read gyms, also without a login, because the registration needs them. Only superusers change them.
    - Deleting a gym keeps its users; their `main_gym` is empty afterwards.
    """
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

    def __str__(self):
        return self.name

    @classmethod
    def of_user(cls, user):
        """The main gym and the gyms selected in the settings."""
        return cls.objects.filter(models.Q(sdcuser=user.pk) | models.Q(guests__user=user.pk)).distinct()

    class SearchForm(AbstractSearchForm):
        """A default search form used in the list view. You can delete it if you dont need it"""
        CHOICES = (("name", _("Name")), ("city", _("City")))
        PLACEHOLDER = ""
        DEFAULT_CHOICES = CHOICES[0][0]
        SEARCH_FIELDS = ("name", "city", "postal_code")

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


class SdcUser(AbstractBaseUser, PermissionsMixin, SdcModel):
    """
    A user account. The `email` is unique and used to log in.
    
    - `display_name` is what others see at a `ClimbingDate`. It is optional; `public_name` never falls back to the e-mail.
    - `main_gym` is the user's gym and `account_number` the membership number there; both together are unique.
    - `is_confirmed`: the user completed the last step of the registration. `email_confirmed`: the user opened the link in
      the e-mail; a changed address has to be confirmed again. Clients cannot set either of them in a form.
    - Saving a new user also creates the `UserSettings`.
    - Anyone may register. Users read and edit only their own account; only superusers see and delete others.
    - Deleting a user also deletes the settings, the planned days and all finished workouts.
    - Created in `<register-a>`.
    """
    email = models.EmailField(_('E-mail'), unique=True)
    display_name = models.CharField(_('Display name'), max_length=50, blank=True, default='', help_text=_(
        'Other users see this name at climbing dates. Your e-mail address is never shown to them.'))
    account_number = models.CharField(_('Account number'), max_length=20)

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_confirmed = models.BooleanField(default=False)
    email_confirmed = models.BooleanField(default=False)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    main_gym = models.ForeignKey(Gym, null=True, on_delete=models.SET_NULL, verbose_name=_('My Gym'))

    objects = SdcUserManager()

    @property
    def public_name(self):
        return self.display_name or _('No name')

    @property
    def is_email_confirmed(self):
        return self.email_confirmed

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

    class SdcMeta(AbstractSdcUser.SdcMeta):
        """Meta data information needed to manage all SDC operations."""
        edit_form = "main_app.forms.SdcUserChangeForm"
        create_form = "main_app.forms.SdcUserCreationForm"
        password_form = "main_app.forms.SdcUserPasswordForm"
        html_detail_template = "main_app/models/SdcUser/SdcUser_details.html"
        # Do not delete unconfirmed users in on_disconnected(): SDC >= 0.159 calls it on every closed socket with
        # all rows of the socket's filter, which for an unfiltered socket are all users.

    @classmethod
    def render(cls, template_name, context=None, request=None, using=None):
        if template_name == cls.SdcMeta.html_list_template:
            sf = cls.SearchForm(data=context.get("filter", {}))
            context = context | handle_search_form(context["instances"], sf, range=10)
        return render_to_string(template_name=template_name, context=context, request=request, using=using)

    # SDC's rules: anyone may register, users read and edit only themselves, only superusers delete.
    @classmethod
    def is_authorised(cls, user, action, obj):
        return sdc_user_is_authorised(user, action, obj)

    @classmethod
    def get_queryset(cls, user, action, obj):
        return sdc_user_get_queryset(cls, user, action, obj)


class SportsEquipmentManager(models.Manager):
    def get_by_natural_key(self, name_en, weight):
        equipment = self.filter(name_en=name_en, weight=weight).order_by('pk').first()
        if equipment is None:
            raise self.model.DoesNotExist(f'No equipment "{name_en}" ({weight})')
        return equipment


class SportsEquipment(PublicReadOnly, models.Model, SdcModel):
    """
    Something an exercise needs, such as a pull-up bar or a kettlebell.
    
    - `name_en` is required. Without `name_de` the English name is shown in German, too.
    - `weight` in kg is optional and belongs to the identity: the same thing with another weight is other equipment.
    - Users select what they own in their `UserSettings`. An exercise is only planned for users who have all of its
      equipment. Walls, doorways and chairs count as always available and are not listed here.
    - Everyone may read the equipment, only superusers change it.
    """
    name_en = models.CharField(_("Name of equipment"), max_length=255)
    name_de = models.CharField(_("Name of equipment (DE)"), blank=True, default="", max_length=255)
    weight = models.FloatField(_("Weight in KG"), null=True, blank=True)
    image = models.ImageField(upload_to="equipment/", null=True, blank=True)

    objects = SportsEquipmentManager()

    def __str__(self):
        return self.full_name()

    def natural_key(self):
        """Exercise.json names the equipment like this, because its pk differs between databases."""
        return self.name_en, self.weight

    @property
    def name(self):
        language = get_language()
        if language == 'de':
            return self.name_de or self.name_en

        return self.name_en


    def full_name(self):
        if self.weight is not None:
            return f'{self.name} ({self.weight:g} kg)'
        return self.name

    class SearchForm(AbstractSearchForm):
        """A default search form used in the list view. You can delete it if you dont need it"""
        CHOICES = (("name_en", _("Name")),)
        PLACEHOLDER = ""
        DEFAULT_CHOICES = CHOICES[0][0]
        SEARCH_FIELDS = ("name_en", "name_de")

    class _SdcMeta:
        """Meta data information needed to manage all SDC operations."""
        edit_form = "main_app.forms.SportsEquipmentForm"
        create_form = "main_app.forms.SportsEquipmentForm"
        html_list_template = "main_app/models/SportsEquipment/SportsEquipment_list.html"
        html_detail_template = "main_app/models/SportsEquipment/SportsEquipment_details.html"
        html_select_template = "main_app/models/SportsEquipment/SportsEquipment_search_select.html"

    @classmethod
    def render(cls, template_name, context=None, request=None, using=None):
        if template_name == cls.SdcMeta.html_list_template:
            sf = cls.SearchForm(data=context.get("filter", {}))
            context = context | handle_search_form(context["instances"], sf, range=10)
        return render_to_string(template_name=template_name, context=context, request=request, using=using)


@receiver(pre_save, sender=SportsEquipment)
def keep_equipment_image(instance, raw, **kwargs):
    """Exercise.json has no equipment images: loading it must not remove the image of existing equipment."""
    if raw and instance.pk and not instance.image:
        instance.image = SportsEquipment.objects.filter(pk=instance.pk).values_list('image', flat=True).first()


class WorkoutGroup(SuperuserOnly, models.Model, SdcModel):
    """
    Not used yet: a placeholder for groups of users. It has no fields and nothing refers to it.
    
    - Only superusers have access.
    """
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


class UserSettings(OwnerOnly, models.Model, SdcModel):
    """
    What a user can do and when: the basis of the training plan. Exactly one record per `SdcUser`, created with the account.
    
    - `bouldering_grade` (Font) and `climbing_grade` (UIAA) are the project grades, stored as index of the grade lists;
      -1 means that the user does not boulder or climb. The better one decides how hard the exercises are.
    - `monday` to `sunday`: `no` (no time), `home` (workout), `gym` (climbing, every other time with a short workout) or
      `outdoor` (only a climbing exercise, no workout).
    - `equipment` is what the user owns; other exercises are not planned. `gyms` has no effect on the plan, but on which
      `ClimbingDate`s the user sees.
    - `workout_plan` and `workout_points` are calculated from grades and weekdays and cannot be edited.
    - Changing a grade, a weekday or the equipment removes the planned days from today on. They are planned again when the
      calendar is shown. Past days and days with a finished workout stay.
    - Users read and edit only their own settings: in `<settings-editor>` and in `<register-b>`. `<calender-view>` shows
      them as calendar of this and the next week, which also plans missing days.
    """
    owner_actions = READ_ACTIONS + EDIT_ACTIONS

    user = models.OneToOneField(SdcUser, null=True, on_delete=models.CASCADE, related_name='settings')
    gyms = models.ManyToManyField(Gym, blank=True, related_name="guests", verbose_name=_('Gyms'))
    equipment = models.ManyToManyField(SportsEquipment, blank=True, related_name="guests",
                                       verbose_name=_('Equipment'))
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
    """
    The workout plan is a coded String, it contains a workout plane for one week: Monday to Sunday.
    The pattern of the string is: <FACTOR>:<TYPE>,<TYPE>,<TYPE>,<TYPE>,<TYPE>,<TYPE>,<TYPE>.
    Where FACTOR ins a float which has to be be used as the factor for the points per workout.
    TYPE is a encoded Workout type: 
    - a: Alternating between strength and endurance 
    - m: max strength 
    - e: endurance 
    - -: Bouldering or Climbing
    - +: Bouldering or Climbing + Workout
    - _: nothing
    """
    workout_points = models.IntegerField(default=0, null=True, blank=True)

    def calculate_points(self):
        points_boulder = (self.bouldering_grade + 1) / len(FONT_GRADES)
        points_climb = (self.climbing_grade + 1) / len(UIAA_GRADES)

        self.workout_points = math.ceil(MAX_POINTS * max(points_boulder, points_climb))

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
                    workout_plan[i] = 'e' if (iterate_idx % 2) == 0 else 'm'
        factor_decreaser = 0.2 * (sum(len(sublist) for sublist in home_idx) + len(gym_idx))

        factor = max(0.8, 1 / (1 + factor_decreaser))
        self.workout_plan = f"{factor}:{','.join(workout_plan)}"

    def replan(self):
        """
        Removes the days from today on, so that they are planned again. Past days and finished workouts are the
        user's history. Call it before save(), because that makes the open calendars load again.
        """
        days = ExerciseDay.objects.filter(user=self.user, planed_date__gte=timezone.localdate())
        days.exclude(day_plan__logs__isnull=False).delete()

    def _ensure_plan(self):
        if not self.workout_plan:
            self.organize_week()
        if not self.workout_points:
            self.calculate_points()

    def plan_day(self, for_day=None) -> 'ExerciseDay':
        today = timezone.localdate()
        self._ensure_plan()
        if isinstance(for_day, int):
            for_day = today + timedelta(days=(7 + for_day - today.weekday()) % 7)
        elif not isinstance(for_day, date):
            for_day = today

        existing_day = ExerciseDay.objects.filter(user=self.user, planed_date=for_day).first()
        return existing_day or self._create_day(for_day, WorkoutSource(self))

    def _create_day(self, for_day: date, source: 'WorkoutSource') -> Optional['ExerciseDay']:
        """Plans a day that does not exist yet. Returns None for a rest day."""
        day = for_day.weekday()
        [factor, plan] = self.workout_plan.split(':')
        workout_type = plan.split(',')[day]
        if workout_type == '_' and self._weekday_setting(day) == 'outdoor':
            # Climbing without a workout, like some of the days in the gym.
            workout_type = '-'
        if workout_type == '_':
            return None
        points = int(self.workout_points * float(factor))
        try:
            # All or nothing, so that nobody sees a half planned day.
            with transaction.atomic():
                return self._create_day_objects(for_day, workout_type, points, source)
        except IntegrityError:
            # A second open calendar was faster.
            return ExerciseDay.objects.get(user=self.user, planed_date=for_day)

    def _weekday_setting(self, day: int) -> str:
        return (self.monday, self.tuesday, self.wednesday, self.thursday, self.friday, self.saturday, self.sunday)[day]

    def _next_strain(self, for_day):
        """The focus for a workout on this day: the one after the last workout's, and that workout's type."""
        strain_order = ['a', 'l', 'c']
        last_plan = ExercisePlan.objects.filter(strain__in=strain_order, plan__user=self.user,
                                                plan__planed_date__lt=for_day).order_by('-plan__planed_date', 'pk').first()
        last_strain, last_type = (last_plan.strain, last_plan.e_type) if last_plan else ('c', 'm')
        return strain_order[(strain_order.index(last_strain) + 1) % len(strain_order)], last_type

    def spontaneous_defaults(self):
        """What the dialog for a spontaneous workout suggests: the user's level and the focus that is next."""
        return {'intensity': max(1, min(10, Exercise.grade_intensity(self))),
                'strain': self._next_strain(timezone.localdate() + timedelta(days=1))[0], 'ratio': 5}

    def create_spontaneous(self, intensity: int, strain: str, ratio: int) -> 'ExercisePlan':
        """
        An additional workout for today, whatever the week plan says. It replaces an earlier spontaneous workout of
        today that was not finished; the planned workout stays.

        :param intensity: 1 to 10, used like the intensity that fits the user's grade
        :param strain: focus, a key of STRAIN
        :param ratio: 0 (endurance) to 10 (maximum strength), see Exercise.endurance_to_maximum_strength
        """
        today = timezone.localdate()
        with transaction.atomic():
            # The planned workout of today first: a day that exists is not planned anymore.
            day = self.plan_day(today) or ExerciseDay.objects.get_or_create(
                user=self.user, planed_date=today, defaults={'days': today.weekday()})[0]
            day.day_plan.filter(is_spontaneous=True, logs__isnull=True).delete()
            e_type = 'e' if ratio < 4 else 'm' if ratio > 6 else 'b'
            plan = ExercisePlan.objects.create(plan=day, e_type=e_type, strain=strain, is_spontaneous=True)
            plan.new_set(self, MAX_POINTS * intensity // 10, source=WorkoutSource(self, intensity, ratio))
        return plan

    def _create_day_objects(self, for_day, workout_type, points, source):
        ep_obj = ExerciseDay.objects.create(user=self.user, days=for_day.weekday(), planed_date=for_day, start_time=None)
        e_type = None
        if workout_type in ['e', 'm', 'a', '+']:
            next_strain, last_type = self._next_strain(for_day)
            # Alternating days and the workout after climbing take turns with the last workout.
            e_type = workout_type if workout_type in ['e', 'm'] else ('m' if last_type == 'e' else 'e')
            new_day = ExercisePlan.objects.create(e_type=e_type, strain=next_strain, plan=ep_obj)
            new_day.new_set(self, points, short=workout_type == '+', source=source)
        if workout_type in ['-', '+']:
            ep_obj.climbing_exercise = source.climbing_exercise(for_day, e_type)
            ep_obj.save(update_fields=['climbing_exercise'])
        return ep_obj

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
        if template_name == cls.SdcMeta.html_detail_template:
            context = context | context["instance"]._prepare_detail_context()
        return render_to_string(template_name=template_name, context=context, request=request, using=using)

    def _prepare_detail_context(self):
        week = [(self.monday, self.get_monday_display()),
                (self.tuesday, self.get_tuesday_display()),
                (self.wednesday, self.get_wednesday_display()),
                (self.thursday, self.get_thursday_display()),
                (self.friday, self.get_friday_display()),
                (self.saturday, self.get_saturday_display()),
                (self.sunday, self.get_sunday_display())]
        week = [{'v': v, 'd': d} for v, d in week]
        labels = dict(TIME_CHOICES)

        def past_label(day_setting, content):
            # The settings may have changed since that day: only say what the kept day still shows.
            if not content:
                kind = 'outdoor' if day_setting['v'] == 'outdoor' else 'gym'
            else:
                kind = 'gym' if day_setting['v'] == 'gym' else 'home'
            return {'v': kind, 'd': labels[kind]}

        now = timezone.localdate()
        last_monday = now - timedelta(days=now.weekday())
        dates = [last_monday + timedelta(days=i) for i in range(14)]

        def load_days():
            days = ExerciseDay.objects.filter(user=self.user, planed_date__range=(dates[0], dates[-1]))
            return {day.planed_date: day for day in days.prefetch_related('day_plan__logs')}

        exercise_days = load_days()
        # Past days are history: show them, but do not plan them afterwards.
        missing = [day for day in dates if day >= now and day not in exercise_days]
        if missing:
            self._ensure_plan()
            source = WorkoutSource(self)
            if any([self._create_day(day, source) for day in missing]):
                exercise_days = load_days()

        climbing_dates, later_climbing_dates = {}, []
        published = ClimbingDate.visible_to(self.user).filter(date__date__gte=dates[0])
        published = published.select_related('gym', 'publisher').prefetch_related('participants')
        for climbing_date in published.order_by('date', 'pk'):
            climbing_date.is_own = climbing_date.publisher_id == self.user.pk
            climbing_date.is_joined = any(user.pk == self.user.pk for user in climbing_date.participants.all())
            day = timezone.localdate(climbing_date.date)
            if day > dates[-1]:
                later_climbing_dates.append(climbing_date)
            else:
                climbing_dates.setdefault(day, []).append(climbing_date)

        def day_context(week_day):
            is_past = week_day < now
            exercise_day = exercise_days.get(week_day)
            plans, expected_day = [], None
            if exercise_day is not None:
                plans = list(exercise_day.day_plan.all())
                expected_day = week[week_day.weekday()]
                if is_past:
                    expected_day = past_label(expected_day, plans)
                if expected_day['v'] not in ('gym', 'outdoor') and plans and all(plan.is_spontaneous for plan in plans):
                    expected_day = {'v': 'home', 'd': _('Spontaneous workout')}
            return {
                'pk': exercise_day.pk if exercise_day else None,
                'date': week_day,
                'is_today': now == week_day,
                'is_past': is_past,
                'is_completed': any(plan.logs.all() for plan in plans),
                'plans': plans,
                'expected_day': expected_day,
                'climbing_dates': climbing_dates.get(week_day, []),
            }

        days = [day_context(day) for day in dates]
        unfinished = WorkoutProgress.objects.filter(user=self.user).select_related('plan__plan').first()
        return {'weeks': [days[:7], days[7:]], 'unfinished': unfinished, 'later_climbing_dates': later_climbing_dates}

    def save(self, *args, **kwargs):

        if self.pk:
            grades = (self.__class__.objects.values('bouldering_grade', 'climbing_grade').get(pk=self.pk))
            is_grade_change = any([getattr(self, k) != v for k,v in grades.items()])
            days = (self.__class__.objects.values('monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday').get(pk=self.pk))
            is_days_change = any([getattr(self, k) != v for k,v in days.items()])
            if is_grade_change:
                self.calculate_points()
            if is_grade_change or is_days_change:
                self.organize_week()
        else:
            self.calculate_points()
            self.organize_week()

        super().save(*args, **kwargs)



class ClimbingExercises(PublicReadOnly, models.Model, SdcModel):
    """
    A training idea for the wall, such as climbing a pyramid of grades. One belongs to each climbing day.

    - `title_en` is unique. Without `title_de` or `description_de` the English text is shown in German, too.
    - `endurance_to_maximum_strength` (0 is pure endurance, 10 pure maximum strength): the closer it is to the workout
      of the day, the more likely it is chosen.
    - The planning chooses one for each `ExerciseDay` in the gym or outdoors, on top of the workout. It is not part of
      `<run-workout>`, only shown in `<exercise-day-overview>`, after the warmup.
    - Everyone may read them, only superusers change them. Deleting one keeps the days it was planned for.
    """
    title_en = models.CharField(_('Title'), max_length=255, unique=True)
    title_de = models.CharField(_('Title (DE)'), max_length=255, default='', blank=True)
    description_en = models.TextField(_('Description'), default='', blank=True)
    description_de = models.TextField(_('Description (DE)'), default='', blank=True)
    endurance_to_maximum_strength = models.IntegerField(
        help_text=_('0 is pure endurance, 10 is pure maximum strength.'),
        validators=[MinValueValidator(0), MaxValueValidator(10)])
    image = models.ImageField(_('Image'), upload_to="climbing_exercises/", null=True, blank=True)

    @property
    def title(self):
        return (get_language() == 'de' and self.title_de) or self.title_en

    @property
    def description(self):
        return (get_language() == 'de' and self.description_de) or self.description_en

    def __str__(self):
        return self.title

    class SearchForm(AbstractSearchForm):
        """A default search form used in the list view. You can delete it if you dont need it"""
        CHOICES = (("title_en", _("Title")),)
        PLACEHOLDER = ""
        DEFAULT_CHOICES = CHOICES[0][0]
        SEARCH_FIELDS = ("title_en", "title_de")

    class SdcMeta:
        """Meta data information needed to manage all SDC operations."""
        edit_form = "main_app.forms.ClimbingExercisesForm"
        create_form = "main_app.forms.ClimbingExercisesForm"
        html_list_template = "main_app/models/ClimbingExercises/ClimbingExercises_list.html"
        html_detail_template = "main_app/models/ClimbingExercises/ClimbingExercises_details.html"

    @classmethod
    def render(cls, template_name, context=None, request=None, using=None):
        if template_name == cls.SdcMeta.html_list_template:
            sf = cls.SearchForm(data=context.get("filter", {}))
            context = context | handle_search_form(context["instances"], sf, range=10)
        return render_to_string(template_name=template_name, context=context, request=request, using=using)


class ExerciseDay(OwnerOnly, models.Model, SdcModel):
    """
    One planned day in a user's calendar; at most one record per user and date. Rest days have no record,
    unless the user starts a spontaneous workout.
    
    - `planed_date` is the date, `days` its weekday (0 is Monday). `start_time` is not used yet.
    - A day with an `ExercisePlan` has a workout; a day without one is for climbing only.
    - `climbing_exercise`: what to do at the wall. Only set on days in the gym or outdoors.
    - Created automatically when the calendar is shown. Afterwards only spontaneous workouts are added. Changed settings delete the days from
      today on, except for those with a finished workout.
    - Users read only their own days, in `<exercise-day-overview>`; the button "Run" there starts the workout.
    """
    user = models.ForeignKey(SdcUser, on_delete=models.CASCADE)
    days = models.IntegerField()
    planed_date = models.DateField()
    start_time = models.DateTimeField(default=None, null=True, blank=True)
    climbing_exercise = models.ForeignKey(ClimbingExercises, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        unique_together = (("user", "planed_date"),)

    @property
    def has_planned_workout(self):
        """Whether there is a workout from the week plan, and not only climbing or a spontaneous workout."""
        return any(not plan.is_spontaneous for plan in self.day_plan.all())

    class SearchForm(AbstractSearchForm):
        """A default search form used in the list view. You can delete it if you dont need it"""
        CHOICES = (("id", "Id"),)
        PLACEHOLDER = ""
        DEFAULT_CHOICES = CHOICES[0][0]
        SEARCH_FIELDS = ("id",)

    class SdcMeta:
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


class Exercise(PublicReadOnly, models.Model, SdcModel):
    """
    An exercise or a stretch of the catalogue from which all workouts are put together.
    
    - `name_en` is unique. Without `name_de` or `help_text_de` the English text is shown in German, too.
    - `e_type`: counted in repetitions (`r`) or held for seconds (`s`). Exercises with `g` or `o` are never planned.
    - `warm`, `main` and `cool` say in which parts of a workout it may appear. Stretches are only for the cooldown.
    - `intensity_factor` (1 to 10): how hard it is. Main sets take exercises that fit the user's grade, and harder ones get
      fewer repetitions.
    - `strain_arms`, `strain_legs`, `strain_core` (0 to 10) and `endurance_to_maximum_strength` (0 is pure endurance, 10
      pure maximum strength) make it more or less likely on a day with that focus.
    - `equipment`: only users who have all of it get the exercise.
    - Everyone may read exercises, only superusers change them. Deleting one also removes it from planned workouts.
    """
    name_en = models.CharField(_('Name'), max_length=255, unique=True)
    help_text_en = models.TextField(_('Help text'), default='', blank=True)
    name_de = models.CharField(_('Name (DE)'), max_length=255, default='', blank=True)
    help_text_de = models.TextField(_('Help text (DE)'), default='', blank=True)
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
                              choices=(('s', _('per Second')), ('r', _('Repetition')), ('g', _('Gym')),
                                       ('o', _('Outdoor'))),
                              default='r', max_length=2)
    warm = models.BooleanField(default=True)
    cool = models.BooleanField(default=True)
    main = models.BooleanField(default=True)


    @property
    def help_text(self):
        language = get_language()
        if language == 'de':
            return self.help_text_de or self.help_text_en

        return self.help_text_en


    @property
    def name(self):
        language = get_language()
        if language == 'de':
            return self.name_de or self.name_en

        return self.name_en

    @classmethod
    def available_for(cls, user_settings, set_type):
        """The exercises of a set type that the user has all the equipment for."""
        missing = SportsEquipment.objects.exclude(pk__in=user_settings.equipment.values('pk'))
        return cls.objects.filter(e_type__in=['r', 's'], **{set_type: True}).exclude(equipment__in=missing)

    @staticmethod
    def grade_intensity(user_settings):
        """The intensity factor (0 to 10) that fits the user's grade best."""
        current_state = max(user_settings.bouldering_grade / len(FONT_GRADES),
                            user_settings.climbing_grade / len(UIAA_GRADES))
        return math.floor((current_state * 10) + 0.5)

    @staticmethod
    def intensity_window(intensity, margin=2):
        """The intensity factors around ``intensity``, without the two limits."""
        return max(0, intensity - margin), min(11, intensity + margin)

    @classmethod
    def get_all(cls, user_settings, set_type):
        if set_type == 'main':
            min_intensity, max_intensity = cls.intensity_window(cls.grade_intensity(user_settings))
        else:
            min_intensity = 0
            max_intensity = 11

        return cls.available_for(user_settings, set_type).filter(intensity_factor__gt=min_intensity,
                                                                 intensity_factor__lt=max_intensity)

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

    def amount(self, share: float, set_type: Literal['warm', 'cool', 'main']) -> int:
        """Repetitions or seconds worth ``share`` points, within AMOUNT_LIMITS. Seconds are multiples of 5."""
        minimum, maximum, scale = AMOUNT_LIMITS[set_type][self.e_type]
        amount = scale * share / self.points()
        amount = 5 * round(amount / 5) if self.e_type == 's' else math.ceil(amount)
        return min(maximum, max(minimum, amount))

    def __str__(self):
        return self.name

    class SearchForm(AbstractSearchForm):
        """A default search form used in the list view. You can delete it if you dont need it"""
        CHOICES = (("id", "Id"),)
        PLACEHOLDER = ""
        DEFAULT_CHOICES = CHOICES[0][0]
        SEARCH_FIELDS = ("id",)

    class SdcMeta:
        """Meta data information needed to manage all SDC operations."""
        edit_form = "main_app.forms.ExerciseForm"
        create_form = "main_app.forms.ExerciseForm"
        html_list_template = "main_app/models/Exercise/Exercise_list.html"
        html_detail_template = "main_app/models/Exercise/Exercise_details.html"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

    @classmethod
    def render(cls, template_name, context=None, request=None, using=None):
        if template_name == cls.SdcMeta.html_list_template:
            sf = cls.SearchForm(data=context.get("filter", {}))
            context = context | handle_search_form(context["instances"], sf, range=10)
        return render_to_string(template_name=template_name, context=context, request=request, using=using)


class ExercisePlan(OwnerOnly, models.Model, SdcModel):
    """
    The workout of an `ExerciseDay` (field `plan`). It has three `ExerciseSet`s: warmup, main part and cooldown.
    
    - `e_type` is the kind of training: `e` endurance, `m` maximum strength or `b` balanced. `strain` is the focus: `a` arms, `l` legs or
      `c` core; it changes in this order from workout to workout.
    - `workout_pattern` is not used.
    - `is_spontaneous`: not from the week plan, but set up by the user in `<run-now>`. A new one replaces the
      unfinished one of the same day.
    - A planned workout is created with its day; all are deleted with it. A finished workout stays in the statistics (`WorkoutLog`).
    - Users read only their own workouts. `<run-workout>` runs one, its id is the argument `workout`.
    """
    owner_lookup = 'plan__user'

    e_type = models.CharField(max_length=2,
                              choices=WORKOUT_TYPE)
    strain = models.CharField(max_length=2, choices=STRAIN)
    workout_pattern = models.CharField(max_length=255, default="")
    is_spontaneous = models.BooleanField(default=False)
    plan = models.ForeignKey(ExerciseDay, on_delete=models.CASCADE, related_name="day_plan")

    def __str__(self):
        return f'{self.get_e_type_display()} ({self.get_strain_display()})'

    def strain_to_key(self):
        if self.strain == 'a':
            return 'strain_arms'
        if self.strain == 'l':
            return 'strain_legs'
        return 'strain_core'


    class SearchForm(AbstractSearchForm):
        """A default search form used in the list view. You can delete it if you dont need it"""
        CHOICES = (("id", "Id"),)
        PLACEHOLDER = ""
        DEFAULT_CHOICES = CHOICES[0][0]
        SEARCH_FIELDS = ("id",)

    class SdcMeta:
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

    @property
    def sets(self):
        sets = list(self.exerciseset_set.select_related('pattern'))
        sets.sort(key=lambda o: o.get_idx())
        return sets

    def new_set(self, user_settings: UserSettings, points, short=False, source=None):
        source = source or WorkoutSource(user_settings)
        ExerciseSet.create_new(user_settings, self, MAX_POINTS // 5, 'warm', source=source)
        ExerciseSet.create_new(user_settings, self, points, 'main', short, source=source)
        ExerciseSet.create_new(user_settings, self, MAX_POINTS // 5, 'cool', source=source)


class WorkoutLog(models.Model):
    """
    A finished workout: one row per workout and day. It outlives its plan. Only written by the server call
    ``RunWorkout.save_workout``, so it has no SDC mirror.
    """
    MAX_DURATION = 6 * 60 * 60

    user = models.ForeignKey(SdcUser, on_delete=models.CASCADE, related_name='workout_logs')
    plan = models.ForeignKey(ExercisePlan, on_delete=models.SET_NULL, null=True, related_name='logs')
    date = models.DateField()
    duration = models.PositiveIntegerField(help_text=_('Seconds'))
    rating = models.SmallIntegerField(choices=WORKOUT_RATING, null=True, blank=True)

    class Meta:
        ordering = ['-date', '-pk']
        constraints = [models.UniqueConstraint(fields=['plan', 'date'], name='one_log_per_plan_and_day')]

    def __str__(self):
        return f'{self.user} {self.date}'

    @classmethod
    def extra_rounds(cls, user) -> int:
        """
        How many rounds the ratings add to the main sets: one more after RATINGS_IN_A_ROW times 'too easy', one less
        after as many 'too hard'. Always counted from all ratings, so a corrected rating also corrects the result.
        Workouts without a rating are skipped.
        """
        lowest, highest = EXTRA_ROUNDS_LIMITS
        extra, last, in_a_row = 0, 0, 0
        for rating in cls.objects.filter(user=user, rating__isnull=False).order_by('date', 'pk').values_list('rating', flat=True):
            in_a_row = in_a_row + 1 if rating == last else 1
            last = rating
            if rating != 0 and in_a_row == RATINGS_IN_A_ROW:
                extra = max(lowest, min(highest, extra - rating))
                in_a_row = 0
        return extra

    @classmethod
    def statistics(cls, user, weeks=8):
        """Workouts of the last weeks (oldest first), the totals and the weeks in a row with a workout."""
        today = timezone.localdate()
        this_monday = today - timedelta(days=today.weekday())
        per_week = {}
        total = 0
        for day, duration in cls.objects.filter(user=user).values_list('date', 'duration'):
            week = per_week.setdefault(day - timedelta(days=day.weekday()), {'count': 0, 'seconds': 0})
            week['count'] += 1
            week['seconds'] += duration
            total += 1

        # The current week only counts once it has a workout, but it does not end the streak before it is over.
        monday = this_monday if this_monday in per_week else this_monday - timedelta(days=7)
        streak = 0
        while monday in per_week:
            streak += 1
            monday -= timedelta(days=7)

        shown = []
        for idx in range(weeks - 1, -1, -1):
            monday = this_monday - timedelta(days=7 * idx)
            week = per_week.get(monday, {'count': 0, 'seconds': 0})
            shown.append({'monday': monday, 'count': week['count'], 'minutes': round(week['seconds'] / 60)})
        highest = max(week['count'] for week in shown)
        for week in shown:
            week['height'] = round(100 * week['count'] / highest) if highest else 0
        return {'weeks': shown, 'highest': highest, 'streak': streak, 'total': total, 'this_week': shown[-1]['count']}


class WorkoutProgress(models.Model):
    """
    How far the user got in the last started workout; deleted when it is finished. One row per user: another workout
    replaces it. Only written by the server calls of ``RunWorkout``, so it has no SDC mirror.
    """
    user = models.OneToOneField(SdcUser, on_delete=models.CASCADE, related_name='workout_progress')
    plan = models.ForeignKey(ExercisePlan, on_delete=models.CASCADE, related_name='progress')
    position = models.PositiveIntegerField()  # number of exercises done, over all sets and rounds
    duration = models.PositiveIntegerField(help_text=_('Seconds'))

    def __str__(self):
        return f'{self.user} {self.position}'


class WorkoutPattern(models.Model):
    """
    The structure of an exercise set: how many exercises a round has and how the effort is spread. Created by ``pattern_seed``.
    
    ``pattern`` has one number per exercise of a round, ``repetition`` one per round, both separated by commas. An exercise's
    share of the points of the set is the product of both: with "1,1" and "1,2" the second round is twice as hard as the
    first one. ``ExerciseSet.number_of_rounds()`` may shorten or extend the rounds.
    
    ``warm``, ``main`` and ``cool`` say for which sets the pattern may be chosen. ``pause`` is not used. It has no SDC mirror.
    """
    pattern = models.CharField(max_length=255)
    repetition = models.CharField(max_length=255, default="1")
    pause = models.IntegerField(default=100)
    warm = models.BooleanField(default=False)
    cool = models.BooleanField(default=False)
    main = models.BooleanField(default=False)

    class Meta:
        unique_together = ("pattern", "repetition")

    @property
    def repetition_list(self):
        return  [int(x) for x in self.repetition.split(',')]

    @property
    def pattern_list(self):
        return  [int(x) for x in self.pattern.split(',')]

    @property
    def number_of_exercises(self):
        return len(self.pattern.split(','))

    def get_normalized_pattern(self, points: int) -> list[int]:
        origen_pattern = self.pattern_list
        rep = self.repetition_list
        pattern = []
        for r_factor in rep:
            pattern += [x * r_factor for x in origen_pattern]
        total_factor = sum(pattern)

        return [round(x * points / total_factor) for x in pattern]




class WorkoutSource:
    """
    What the workouts of one user are made of. Loaded once, however many days are planned. A spontaneous workout sets
    the intensity (otherwise the one of the grade) and the ratio (otherwise the one of the plan's type).
    """

    def __init__(self, user_settings: UserSettings, intensity: Optional[int] = None, ratio: Optional[int] = None):
        self.user_settings = user_settings
        self.intensity = Exercise.grade_intensity(user_settings) if intensity is None else intensity
        self.ratio = ratio
        self._exercises = {}

    @cached_property
    def _patterns(self):
        return list(WorkoutPattern.objects.all())

    @cached_property
    def extra_rounds(self):
        return WorkoutLog.extra_rounds(self.user_settings.user)

    @cached_property
    def _climbing_exercises(self):
        return list(ClimbingExercises.objects.all())

    def climbing_exercise(self, for_day: date, e_type: Optional[str] = None) -> Optional[ClimbingExercises]:
        """
        Weighted random choice: exercises close to the type of the workout (0 endurance, 10 maximum strength) are more
        likely, without a workout all are equal. Not the one of the climbing day before, if there are others.
        """
        last = ExerciseDay.objects.filter(user=self.user_settings.user, planed_date__lt=for_day,
                                          climbing_exercise__isnull=False).order_by('-planed_date').first()
        exercises = self._climbing_exercises
        if last is not None:
            exercises = [e for e in exercises if e.pk != last.climbing_exercise_id] or exercises
        if not exercises:
            return None
        ratio = {'e': 0, 'm': 10}.get(e_type)
        weights = [1 if ratio is None else 11 - abs(ratio - e.endurance_to_maximum_strength) for e in exercises]
        return random.choices(exercises, weights)[0]

    def patterns(self, set_type):
        return [pattern for pattern in self._patterns if getattr(pattern, set_type)]

    def exercises(self, set_type):
        if set_type not in self._exercises:
            exercises = list(Exercise.available_for(self.user_settings, set_type))
            if set_type == 'main':
                exercises = self._for_intensity(exercises)
            self._exercises[set_type] = exercises
        return self._exercises[set_type]

    def _for_intensity(self, exercises):
        """
        The exercises in the window around the intensity. The window grows until there are enough of them:
        with only a few, a workout would repeat the same exercise again and again.
        """
        for margin in range(2, 12):
            low, high = Exercise.intensity_window(self.intensity, margin)
            candidates = [exercise for exercise in exercises if low < exercise.intensity_factor < high]
            if len(candidates) >= MIN_CANDIDATES:
                return candidates
        return exercises


class ExerciseSet(OwnerOnly, models.Model, SdcModel):
    """
    One part of a workout: warmup (`warm`), main part (`main`) or cooldown (`cool`), see `set_type`.
    
    - Belongs to an `ExercisePlan` (the field is called `day`). Its `WorkoutPattern` sets how many exercises a round has.
    - The exercises of all rounds with their repetitions or seconds are stored as `ExerciseElement`s. They are chosen at
      random, but fit the user's grade and equipment and the focus of the day.
    - Main sets have more rounds the better the user is; ratings of finished workouts add or remove rounds.
    - `start_time` is not used yet.
    - Created and deleted with its workout. Users read only their own sets.
    """
    owner_lookup = 'day__plan__user'

    start_time = models.DateTimeField(null=True, blank=True)
    set_type = models.CharField(default='main', choices=WORKOUT_SET_TYPE, max_length=5)
    day = models.ForeignKey(ExercisePlan, on_delete=models.CASCADE)
    pattern = models.ForeignKey(WorkoutPattern, on_delete=models.CASCADE)

    def __str__(self):
        return self.get_set_type_display()

    def get_idx(self):
        return [x[0] for x in WORKOUT_SET_TYPE].index(self.set_type)

    @property
    def all_exercises(self):
        return Exercise.objects.filter(used_in__exerciseSet=self).distinct()

    @property
    def repetition_iterator(self):
        exercises = list(self.exercises.select_related('exercise'))
        x = self.pattern.number_of_exercises
        return [exercises[i:i+x] for i in range(0, len(exercises), x)]

    class SearchForm(AbstractSearchForm):
        """A default search form used in the list view. You can delete it if you dont need it"""
        CHOICES = (("id", "Id"),)
        PLACEHOLDER = ""
        DEFAULT_CHOICES = CHOICES[0][0]
        SEARCH_FIELDS = ("id",)

    class SdcMeta:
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
    def random_pick_exercises(cls, exercises, strain, e_type = '', number_of_picks = 1, ratio = None):
        """
        Weighted random choice. No exercise is picked twice unless there are fewer exercises than picks. The weight is
        the strain plus how close the exercise is to ``ratio`` (0 endurance, 10 maximum strength; default from e_type).
        """
        if ratio is None:
            ratio = {'e': 0, 'm': 10}.get(e_type)
        exercises = list(exercises)
        if not exercises:
            return []

        def weight(exercise):
            fit = 0 if ratio is None else 10 - abs(ratio - exercise.endurance_to_maximum_strength)
            return getattr(exercise, strain) + fit

        res, pool = [], []
        while len(res) < number_of_picks:
            pool = pool or exercises.copy()
            weights = [weight(exercise) for exercise in pool]
            picked = random.choices(range(len(pool)), weights if any(weights) else None)[0]
            res.append(pool.pop(picked))
        return res

    @staticmethod
    def number_of_rounds(pattern_rounds: int, points: int, set_type: Literal['warm', 'cool', 'main'], short=False) -> int:
        """
        Main sets get more rounds the better the user is: from half of the pattern's rounds up to 125 %, half of that
        after climbing (``short``).
        """
        if set_type != 'main':
            return min(pattern_rounds, MAX_WARM_COOL_ROUNDS)
        factor = 0.5 + 0.75 * min(1, points / MAX_POINTS)
        if short:
            return max(1, round(pattern_rounds * factor / 2))
        return max(2, round(pattern_rounds * factor))

    @classmethod
    def create_new(cls, user_settings: UserSettings, exercise_day: ExercisePlan, points: int,
                   set_type: Literal['warm', 'cool', 'main'], short=False, source: Optional[WorkoutSource] = None):
        source = source or WorkoutSource(user_settings)
        patterns = source.patterns(set_type)
        if not patterns:
            return
        pattern = random.choice(patterns)
        np = pattern.get_normalized_pattern(points)

        exercises = cls.random_pick_exercises(source.exercises(set_type), exercise_day.strain_to_key(),
                                              exercise_day.e_type, pattern.number_of_exercises, source.ratio)
        if not exercises:
            raise ValueError(f"No exercise available for a '{set_type}' set - seed the Exercise table.")
        exercise_set = cls.objects.create(day=exercise_day, set_type=set_type, pattern=pattern)
        rounds = cls.number_of_rounds(len(pattern.repetition_list), points, set_type, short)
        if set_type == 'main':
            rounds = max(1, rounds + source.extra_rounds)
        elements = []
        for idx in range(rounds * pattern.number_of_exercises):
            exercise = exercises[idx % len(exercises)]
            # Additional rounds start the pattern again.
            amount = exercise.amount(np[idx % len(np)], set_type)
            elements.append(ExerciseElement(exercise=exercise, exerciseSet=exercise_set, mode=exercise.e_type,
                                            amount=amount, order=idx))
        cls.limit_totals(elements, set_type)
        ExerciseElement.objects.bulk_create(elements)

    @staticmethod
    def limit_totals(elements, set_type):
        """Shortens all rounds of an exercise if they add up to more than MAX_TOTAL, but not below the minimum."""
        totals = {}
        for element in elements:
            totals[element.exercise_id] = totals.get(element.exercise_id, 0) + element.amount
        for element in elements:
            total, limit = totals[element.exercise_id], MAX_TOTAL[element.mode]
            if total > limit:
                step = 5 if element.mode == 's' else 1
                amount = step * math.floor(element.amount * limit / total / step)
                element.amount = max(AMOUNT_LIMITS[set_type][element.mode][0], amount)



class ExerciseElement(models.Model):
    """
    One exercise in one round of an ``ExerciseSet``: "do this so often" or "hold this so long".
    
    ``amount`` counts repetitions (``mode`` "r") or seconds (``mode`` "s"). ``order`` is the position in the set over all rounds,
    so an exercise has one row per round. Written once when the day is planned. It has no SDC mirror.
    """
    exercise = models.ForeignKey(Exercise, on_delete=models.CASCADE, related_name='used_in')
    exerciseSet = models.ForeignKey(ExerciseSet, on_delete=models.CASCADE, related_name='exercises')
    mode = models.CharField(max_length=1, choices=(('s', _('per Second')), ('r', _('Repetitions'))), default='s')
    amount = models.IntegerField(default=1)
    order = models.IntegerField()

    class Meta:
        ordering = ["order"]



class ClimbingDate(models.Model, SdcModel):
    """
    A date to climb together in a gym, published by a user for everyone who climbs there.
    
    - Users see the dates in their gyms (`SdcUser.main_gym` and `UserSettings.gyms`) and the ones they published or
      joined.
    - `boulder` and `climbing` say what is planned, the grades how hard. `kidsLt6` to `kidsLt16`: children of that age
      come along.
    - `publisher` is always the logged-in user; only the publisher changes or deletes a date. `participants` are the
      others who joined; everyone who sees the date sees their `display_name`s.
    - `max_participants` counts the publisher, too; empty means no limit. `description` is free text of the publisher.
    - Created and edited in `<publish-climbing-date>`; shown, joined and deleted in `<calender-view>`.
    """
    objects = SdcManager()

    gym = models.ForeignKey(Gym, on_delete=models.CASCADE, verbose_name=_('Gym'))
    date = models.DateTimeField(_('Date and time'))
    publisher = models.ForeignKey(SdcUser, on_delete=models.CASCADE, related_name='published_climbing_dates')
    participants = models.ManyToManyField(SdcUser, blank=True, related_name='climbing_dates')
    max_participants = models.PositiveSmallIntegerField(
        _('Maximum number of participants'), null=True, blank=True, validators=[MinValueValidator(2)],
        help_text=_('Including you. Leave it empty for no limit.'))
    description = models.TextField(_('Description'), max_length=500, blank=True, default='')
    kidsLt6 = models.BooleanField(_("Children younger than 6"), default=False)
    kidsLt10 = models.BooleanField(_("Children younger than 10"), default=False)
    kidsLt16 = models.BooleanField(_("Children younger than 16"), default=False)

    boulder = models.BooleanField(_("We plan to boulder"), default=True)
    climbing = models.BooleanField(_("We plan to climb"), default=True)

    bouldering_grade = models.IntegerField(_('Your Project boulder grade'), choices=FONT_GRADES_CHOICES, default=3)
    climbing_grade = models.IntegerField(_('Your Project climbing grade'), choices=UIAA_GRADES_CHOICES, default=3)

    class SearchForm(AbstractSearchForm):
        """A default search form used in the list view. You can delete it if you dont need it"""
        CHOICES = (("id", "Id"),)
        PLACEHOLDER = ""
        DEFAULT_CHOICES = CHOICES[0][0]
        SEARCH_FIELDS = ("id",)

    class SdcMeta:
        """Meta data information needed to manage all SDC operations."""
        edit_form = "main_app.forms.ClimbingDateForm"
        fields = "__all__"
        exclude = None
        create_form = "main_app.forms.ClimbingDateForm"
        html_list_template = "main_app/models/ClimbingDate/ClimbingDate_list.html"
        html_detail_template = "main_app/models/ClimbingDate/ClimbingDate_details.html"

    @classmethod
    def render(cls, template_name, context=None, request=None, using=None):
        if template_name == cls.SdcMeta.html_list_template:
            sf = cls.SearchForm(data=context.get("filter", {}))
            context = context | handle_search_form(context["instances"], sf,  range=10)
        return render_to_string(template_name=template_name, context=context, request=request, using=using)

    @property
    def children_ages(self):
        """The age limits of the children who come along."""
        return [age for age in (6, 10, 16) if getattr(self, f'kidsLt{age}')]

    @property
    def is_upcoming(self):
        return self.date > timezone.now()

    @property
    def people(self):
        """The publisher and everyone who joined."""
        return [self.publisher, *self.participants.all()]

    @property
    def is_full(self):
        return self.max_participants is not None and len(self.people) >= self.max_participants

    @classmethod
    def joined_by(cls, user):
        """Ids of the dates the user has joined."""
        return cls.participants.through.objects.filter(sdcuser=user.pk).values('climbingdate')

    @classmethod
    def visible_to(cls, user):
        return cls.objects.filter(models.Q(gym__in=Gym.of_user(user)) | models.Q(publisher=user.pk)
                                  | models.Q(pk__in=cls.joined_by(user)))

    def set_participation(self, user, join):
        """False if there is no place left."""
        with transaction.atomic():
            # Locked, so that two users cannot take the last place at the same time.
            locked = ClimbingDate.objects.select_for_update().get(pk=self.pk)
            if not join:
                locked.participants.remove(user.pk)
            elif not locked.participants.filter(pk=user.pk).exists():
                if locked.is_full:
                    return False
                locked.participants.add(user.pk)
        # Changed participants alone send no signal: this makes the open calendars load again. After the transaction,
        # otherwise they would still load the old participants. Only the publisher is saved, because it never changes:
        # every other field could have been edited since this object was loaded.
        self.save(update_fields=['publisher'])
        return True

    @classmethod
    def is_authorised(cls, user, action, obj):
        return user.is_authenticated

    @classmethod
    def get_queryset(cls, user, action, obj):
        if user.is_superuser:
            return cls.objects.all()
        if not user.is_authenticated:
            return cls.objects.none()
        if action in EDIT_ACTIONS + ('named_form', 'delete'):
            return cls.objects.filter(publisher=user.pk)
        return cls.visible_to(user)
