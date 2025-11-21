from django.urls import path, re_path
from . import sdc_views

# Do not add an app_name to this file

urlpatterns = [
    # scd view below
    path('register_c', sdc_views.RegisterC.as_view(), name='scd_view_register_c'),
    path('register_b', sdc_views.RegisterB.as_view(), name='scd_view_register_b'),
    path('register_a', sdc_views.RegisterA.as_view(), name='scd_view_register_a'),
    path('register', sdc_views.Register.as_view(), name='scd_view_register'),
    path('welcome_view', sdc_views.WelcomeView.as_view(), name='scd_view_welcome_view'),
]
