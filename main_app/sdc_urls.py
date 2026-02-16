from django.urls import path, re_path
from . import sdc_views

# Do not add an app_name to this file

urlpatterns = [
    # scd view below
    path('run_workout/<int:workout>', sdc_views.RunWorkout.as_view(), name='scd_view_main_app_run_workout'),
    path('settings_editor', sdc_views.SettingsEditor.as_view(), name='scd_view_main_app_settings_editor'),
    path('stats', sdc_views.Stats.as_view(), name='scd_view_main_app_stats'),
    path('exercise_day_overview', sdc_views.ExerciseDayOverview.as_view(), name='scd_view_main_app_exercise_day_overview'),
    path('calender_entry/<int:plan_id>', sdc_views.CalenderEntry.as_view(), name='scd_view_main_app_calender_entry'),
    path('calender_view', sdc_views.CalenderView.as_view(), name='scd_view_calender_view'),
    path('main_view', sdc_views.MainView.as_view(), name='scd_view_main_view'),
    path('register_c', sdc_views.RegisterC.as_view(), name='scd_view_register_c'),
    path('register_b', sdc_views.RegisterB.as_view(), name='scd_view_register_b'),
    path('register_a', sdc_views.RegisterA.as_view(), name='scd_view_register_a'),
    path('register', sdc_views.Register.as_view(), name='scd_view_register'),
    path('welcome_view', sdc_views.WelcomeView.as_view(), name='scd_view_welcome_view'),
]
