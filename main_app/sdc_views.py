from datetime import timedelta

from django.core.exceptions import PermissionDenied
from django.utils import timezone
from sdc_core.sdc_extentions.views import SDCView, SdcLoginRequiredMixin
from django.shortcuts import render

from main_app.models import ClimbingDate, UserSettings, ExerciseDay, ExercisePlan, WorkoutLog, WorkoutProgress
from main_app.options import STRAIN, WORKOUT_RATING


class WelcomeView(SDCView):
    template_name='main_app/sdc/welcome_view.html'

    def get_content(self, request, *args, **kwargs):
        return render(request, self.template_name)

class Register(SDCView):
    template_name='main_app/sdc/register.html'

    def get_content(self, request, *args, **kwargs):
        return render(request, self.template_name)

class RegisterA(SDCView):
    template_name='main_app/sdc/register_a.html'

    def get_content(self, request, *args, **kwargs):
        return render(request, self.template_name)

class RegisterB(SDCView):
    template_name='main_app/sdc/register_b.html'

    def get_content(self, request, *args, **kwargs):
        return render(request, self.template_name)

class RegisterC(SDCView):
    template_name='main_app/sdc/register_c.html'

    def confirm_registration(self, channel, **kwargs):
        """Marks the registration of the logged-in user as completed."""
        user = channel.user if hasattr(channel, 'user') else channel.scope['user']
        if not user.is_authenticated:
            raise PermissionDenied
        user.is_confirmed = True
        user.save(update_fields=['is_confirmed'])

    def get_content(self, request, *args, **kwargs):
        return render(request, self.template_name)

class MainView(SdcLoginRequiredMixin, SDCView):
    template_name='main_app/sdc/main_view.html'

    def get_content(self, request, *args, **kwargs):
        return render(request, self.template_name)

class CalenderView(SdcLoginRequiredMixin, SDCView):
    template_name='main_app/sdc/calender_view.html'

    @staticmethod
    def _user_and_date(channel, climbing_date):
        user = channel.user if hasattr(channel, 'user') else channel.scope['user']
        if not user.is_authenticated or not RunWorkout._is_number(climbing_date):
            raise PermissionDenied
        found = ClimbingDate.visible_to(user).filter(pk=climbing_date).first()
        if found is None or not found.is_upcoming:
            raise PermissionDenied
        return user, found

    def join_climbing_date(self, channel, climbing_date, join, **kwargs):
        """The user joins the date of somebody else or leaves it again."""
        user, climbing_date = self._user_and_date(channel, climbing_date)
        if climbing_date.publisher_id == user.pk or not isinstance(join, bool):
            raise PermissionDenied
        if not climbing_date.set_participation(user, join):
            raise PermissionDenied

    def delete_climbing_date(self, channel, climbing_date, **kwargs):
        user, climbing_date = self._user_and_date(channel, climbing_date)
        if climbing_date.publisher_id != user.pk:
            raise PermissionDenied
        climbing_date.delete()

    def get_content(self, request, *args, **kwargs):
        return render(request, self.template_name)

class ExerciseDayOverview(SDCView):
    template_name='main_app/sdc/exercise_day_overview.html'

    def get_content(self, request, *args, **kwargs):
        return render(request, self.template_name)

class Stats(SdcLoginRequiredMixin, SDCView):
    template_name='main_app/sdc/stats.html'

    def get_content(self, request, *args, **kwargs):
        return render(request, self.template_name, WorkoutLog.statistics(request.user))

class SettingsEditor(SDCView):
    template_name='main_app/sdc/settings_editor.html'

    def get_content(self, request, *args, **kwargs):
        return render(request, self.template_name)

class RunWorkout(SdcLoginRequiredMixin, SDCView):
    template_name='main_app/sdc/run_workout.html'

    @staticmethod
    def _user_and_plan(channel, plan_id):
        """The plan is None if the day was planned again during the workout."""
        user = channel.user if hasattr(channel, 'user') else channel.scope['user']
        plan = ExercisePlan.objects.filter(pk=plan_id).select_related('plan').first()
        if not user.is_authenticated or (plan is not None and plan.plan.user_id != user.pk):
            raise PermissionDenied
        return user, plan

    @staticmethod
    def _is_number(value):
        return isinstance(value, int) and not isinstance(value, bool)

    def save_progress(self, channel, plan_id, position, duration, **kwargs):
        """Remembers how many exercises are done, so that the calendar can offer to resume the workout."""
        user, plan = self._user_and_plan(channel, plan_id)
        if not self._is_number(position) or not self._is_number(duration) or not 0 < position < 1000:
            raise PermissionDenied
        if plan is None:
            return
        is_shown = WorkoutProgress.objects.filter(user=user, plan=plan).exists()
        WorkoutProgress.objects.update_or_create(user=user, defaults={
            'plan': plan, 'position': position, 'duration': max(0, min(duration, WorkoutLog.MAX_DURATION))})
        if not is_shown:
            # Open calendars listen to the settings: this makes them load again and show the button.
            user.settings.save()

    def load_progress(self, channel, plan_id, **kwargs):
        user, plan = self._user_and_plan(channel, plan_id)
        progress = WorkoutProgress.objects.filter(user=user, plan=plan).first()
        return {'position': progress.position, 'duration': progress.duration} if progress else {'position': 0, 'duration': 0}

    def save_workout(self, channel, plan_id, duration, rating=None, **kwargs):
        """Stores the finished workout. A second call on the same day updates it, e.g. to add the rating."""
        user, plan = self._user_and_plan(channel, plan_id)
        # Also without a plan the workout counts.
        if not self._is_number(duration) or rating not in (None, *dict(WORKOUT_RATING)):
            raise PermissionDenied
        values = {'duration': max(0, min(duration, WorkoutLog.MAX_DURATION))}
        if rating is not None:
            values['rating'] = rating
        rounds_before = WorkoutLog.extra_rounds(user)
        WorkoutLog.objects.update_or_create(user=user, plan=plan, date=timezone.localdate(), defaults=values)
        WorkoutProgress.objects.filter(user=user, plan=plan).delete()
        rounds_change = WorkoutLog.extra_rounds(user) - rounds_before
        settings = user.settings
        if rounds_change:
            settings.replan()
        # Open calendars listen to the settings: this makes them load again and show the mark.
        settings.save()
        return {'rounds_change': rounds_change}

    def get_content(self, request, workout, *args, **kwargs):
        ep = ExercisePlan.objects.filter(pk=workout, plan__user=request.user).first()
        if ep is None:
            return render(request, 'main_app/sdc/run_workout_missing.html')
        return render(request, self.template_name, {'plan':ep, 'ratings': WORKOUT_RATING})


class RunNow(SdcLoginRequiredMixin, SDCView):
    template_name='main_app/sdc/run_now.html'

    def create_workout(self, channel, intensity, strain, ratio, **kwargs):
        """Creates a spontaneous workout for today and returns its id."""
        user = channel.user if hasattr(channel, 'user') else channel.scope['user']
        is_number = RunWorkout._is_number
        if (not user.is_authenticated or not is_number(intensity) or not 1 <= intensity <= 10
                or not is_number(ratio) or not 0 <= ratio <= 10 or strain not in dict(STRAIN)):
            raise PermissionDenied
        plan = user.settings.create_spontaneous(intensity, strain, ratio)
        # Open calendars listen to the settings: this makes them load again and show the workout.
        user.settings.save()
        return {'workout': plan.pk}

    def get_content(self, request, *args, **kwargs):
        return render(request, self.template_name, {**request.user.settings.spontaneous_defaults(), 'strains': STRAIN})


class PublishClimbingDate(SdcLoginRequiredMixin, SDCView):
    template_name='main_app/sdc/publish_climbing_date.html'

    def get_content(self, request, *args, **kwargs):
        return render(request, self.template_name)
