# admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import ClimbingExercises, SdcUser, Gym, SportsEquipment, Exercise, ExerciseSet, WorkoutLog, WorkoutPattern


class SdcUserAdmin(UserAdmin):
    model = SdcUser
    list_display = ("email", "is_staff", "is_active")
    ordering = ("email",)
    #fieldsets = UserAdmin.fieldsets + (
    #    (None, {"fields": ("birthday", "bio")}),
    #)
    #add_fieldsets = UserAdmin.add_fieldsets + (
    #    (None, {"fields": ("birthday", "bio")}),
    #)

admin.site.register(SdcUser, SdcUserAdmin)


class GymAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'boulder', 'climbing', 'training_area')

admin.site.register(Gym, GymAdmin)


class ExerciseAdmin(admin.ModelAdmin):
    list_display =  ('name', 'e_type', 'points')
    list_filter = ('equipment',)
    filter_horizontal = ('equipment',)

admin.site.register(Exercise, ExerciseAdmin)

class ClimbingExercisesAdmin(admin.ModelAdmin):
    list_display = ('title', 'endurance_to_maximum_strength')

admin.site.register(ClimbingExercises, ClimbingExercisesAdmin)


class ExerciseSetAdmin(admin.ModelAdmin):
    list_display =  ('start_time', 'day__plan__user__email')

admin.site.register(ExerciseSet, ExerciseSetAdmin)

class SportsEquipmentAdmin(admin.ModelAdmin):
    list_display = ("full_name",)
    #fieldsets = UserAdmin.fieldsets + (
    #    (None, {"fields": ("birthday", "bio")}),
    #)
    #add_fieldsets = UserAdmin.add_fieldsets + (
    #    (None, {"fields": ("birthday", "bio")}),
    #)

admin.site.register(SportsEquipment, SportsEquipmentAdmin)

class WorkoutPatternAdmin(admin.ModelAdmin):
    list_display = ("pattern",)
    #fieldsets = UserAdmin.fieldsets + (
    #    (None, {"fields": ("birthday", "bio")}),
    #)
    #add_fieldsets = UserAdmin.add_fieldsets + (
    #    (None, {"fields": ("birthday", "bio")}),
    #)

admin.site.register(WorkoutPattern, WorkoutPatternAdmin)


class WorkoutLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'date', 'duration', 'rating')

admin.site.register(WorkoutLog, WorkoutLogAdmin)
