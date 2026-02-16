from datetime import timedelta

from django.utils import timezone
from sdc_core.sdc_extentions.views import SDCView, SdcLoginRequiredMixin
from django.shortcuts import render

from main_app.models import UserSettings, ExerciseDay, ExercisePlan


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

class CalenderEntry(SdcLoginRequiredMixin, SDCView):
    template_name='main_app/sdc/calender_entry.html'

    def get_content(self, request, plan_id, *args, **kwargs):
        ep = ExercisePlan.objects.get(pk=plan_id, plan__user=request.user)
        return render(request, self.template_name, {'plan':ep})

class ExerciseDayOverview(SDCView):
    template_name='main_app/sdc/exercise_day_overview.html'

    def get_content(self, request, *args, **kwargs):
        return render(request, self.template_name)

class Stats(SDCView):
    template_name='main_app/sdc/stats.html'

    def get_content(self, request, *args, **kwargs):
        return render(request, self.template_name)

class SettingsEditor(SDCView):
    template_name='main_app/sdc/settings_editor.html'

    def get_content(self, request, *args, **kwargs):
        return render(request, self.template_name)

class RunWorkout(SDCView):
    template_name='main_app/sdc/run_workout.html'

    def get_content(self, request, workout, *args, **kwargs):
        ep = ExercisePlan.objects.get(pk=workout, plan__user=request.user)
        return render(request, self.template_name, {'plan':ep})