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
        u_settings = UserSettings.objects.get(user=request.user)
        week = [(u_settings.monday, u_settings.get_monday_display()), (u_settings.tuesday, u_settings.get_tuesday_display()), (u_settings.wednesday, u_settings.get_wednesday_display()), (u_settings.thursday, u_settings.get_thursday_display()), (u_settings.friday, u_settings.get_friday_display()), (u_settings.saturday, u_settings.get_saturday_display()), (u_settings.sunday, u_settings.get_sunday_display())]
        week = [{'v': v, 'd': d} for v, d in week]
        def week_iterator():
            now = timezone.now().date()
            last_monday = now - timedelta(days=now.weekday())
            def day_iterator(week_day):

                for day in range(7):
                    exercise_day: ExerciseDay = u_settings.plan_day(week_day)
                    if exercise_day is None:
                        content = []
                        expected_day = None
                    else:
                        content = list(exercise_day.day_plan.all().values_list('id', flat=True))
                        expected_day = week[week_day.weekday()]
                    yield {
                        'date': week_day,
                        'is_today': now == week_day,
                        'is_past': week_day < now,
                        'content': content,
                        'expected_day': expected_day,
                    }
                    week_day += timedelta(days=1)

            for week_idx in range(4):
                yield day_iterator(last_monday)
                last_monday += timedelta(days=7)
        return render(request, self.template_name, {'week_iterator': week_iterator})

class CalenderEntry(SdcLoginRequiredMixin, SDCView):
    template_name='main_app/sdc/calender_entry.html'

    def get_content(self, request, plan_id, *args, **kwargs):
        ep = ExercisePlan.objects.get(pk=plan_id, plan__user=request.user)
        return render(request, self.template_name, {'sets': ep.sets, 'plan':ep})

class ExerciseDayOverview(SDCView):
    template_name='main_app/sdc/exercise_day_overview.html'

    def get_content(self, request, *args, **kwargs):
        return render(request, self.template_name)