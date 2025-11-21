from sdc_core.sdc_extentions.views import SDCView
from django.shortcuts import render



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