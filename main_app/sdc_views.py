from datetime import timedelta

from django.core.exceptions import PermissionDenied
from django.utils import timezone
from sdc_core.sdc_extentions.views import SDCView, SdcLoginRequiredMixin
from django.shortcuts import render

from main_app.models import UserSettings, ExerciseDay, ExercisePlan, WorkoutLog
from main_app.options import WORKOUT_RATING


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

    def save_workout(self, channel, plan_id, duration, rating=None, **kwargs):
        """Stores the finished workout. A second call on the same day updates it, e.g. to add the rating."""
        user = channel.user if hasattr(channel, 'user') else channel.scope['user']
        plan = ExercisePlan.objects.filter(pk=plan_id).select_related('plan').first()
        if plan is not None and plan.plan.user_id != user.pk:
            raise PermissionDenied
        # Without a plan, the day was planned again during the workout. The workout still counts.
        is_number = isinstance(duration, int) and not isinstance(duration, bool)
        if not is_number or rating not in (None, *dict(WORKOUT_RATING)):
            raise PermissionDenied
        values = {'duration': max(0, min(duration, WorkoutLog.MAX_DURATION))}
        if rating is not None:
            values['rating'] = rating
        rounds_before = WorkoutLog.extra_rounds(user)
        WorkoutLog.objects.update_or_create(user=user, plan=plan, date=timezone.localdate(), defaults=values)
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
