from datetime import timedelta

from django.utils import timezone
from sdc_core.sdc_extentions.views import SDCView
from django.shortcuts import render

from main_app.models import UserSettings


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

class MainView(SDCView):
    template_name='main_app/sdc/main_view.html'

    def get_content(self, request, *args, **kwargs):
        return render(request, self.template_name)

class CalenderView(SDCView):
    template_name='main_app/sdc/calender_view.html'

    def get_content(self, request, *args, **kwargs):
        u_settings = UserSettings.objects.get(user=request.user)
        week = [u_settings.monday, u_settings.tuesday, u_settings.wednesday, u_settings.thursday, u_settings.friday, u_settings.saturday, u_settings.sunday]
        def week_iterator():
            now = timezone.now().date()
            last_monday = now - timedelta(days=now.weekday())
            def day_iterator(week_day):
                for day in range(7):
                    yield {
                        'date': week_day,
                        'is_today': now == week_day,
                        'is_past': week_day < now,
                        'content': [week[week_day.weekday()]]
                    }
                    week_day += timedelta(days=1)

            for week_idx in range(4):
                yield day_iterator(last_monday)
                last_monday += timedelta(days=7)
        return render(request, self.template_name, {'week_iterator': week_iterator})