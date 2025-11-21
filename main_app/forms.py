from main_app.mails import send_confirm_email
from main_app.models import WorkoutGroup
from main_app.models import ExerciseDay
from main_app.models import ExercisePlan
from main_app.models import ExerciseSet
from main_app.models import Exercise
from main_app.models import SportsEquipment
from main_app.models import UserSettings
from main_app.models import Gym
from main_app.models import SdcUser
from django.forms.models import ModelForm
from django import forms
from django.contrib.auth.forms import ReadOnlyPasswordHashField

from sdc_tools.widgets import SearchableSelect


class SdcUserCreationForm(ModelForm):
    password1 = forms.CharField(label="Password", widget=forms.PasswordInput)
    password2 = forms.CharField(label="Confirm Password", widget=forms.PasswordInput)

    class Meta:
        model = SdcUser
        fields = ("email", "main_gym", "account_number")
        widgets = {
            "main_gym": SearchableSelect(choices=Gym),
        }

    def clean_password2(self):
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Passwords don’t match")
        return password2

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        if commit:
            send_confirm_email(user)
            user.save()
        return user


class SdcUserChangeForm(forms.ModelForm):
    password = ReadOnlyPasswordHashField()

    class Meta:
        model = SdcUser
        fields = ("email", "main_gym", "account_number", "password", "is_confirmed")
        widgets = {
            "main_gym": SearchableSelect(choices=Gym),
            "is_confirmed": forms.HiddenInput()
        }

    def clean_password2(self):
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Passwords don’t match")
        return password2

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)
        instance = kwargs.get("instance")
        if instance and not instance.is_confirmed:
            self.fields['password1'] = forms.CharField(label="Password", required=False, widget=forms.PasswordInput)
            self.fields['password2'] = forms.CharField(label="Confirm Password", required=False, widget=forms.PasswordInput)
            del self.fields['password']


    def save(self, commit=True):
        if self.instance.email != self.cleaned_data["email"]:
            send_confirm_email(self.instance)

        user = super().save(commit=False)
        new_pw = self.cleaned_data["password1"]
        if not self.instance.is_confirmed and new_pw:
            user.set_password()
        if commit:
            user.save()
        return user


# Form Model Gym

class GymForm(ModelForm):
    class Meta:
        model = Gym
        exclude = "__all__"



# Form Model UserSettings

class UserSettingsForm(ModelForm):
    class Meta:
        model = UserSettings
        exclude = ('user', 'workout_plan', 'workout_points')
        widgets = {
            "gyms": SearchableSelect(choices=Gym, multiple=True),
        }

    def clean(self):
        super(UserSettingsForm, self).clean()

    def save(self, commit=True):
        user = super().save(commit=False)
        user.calculate_points()
        if commit:
            user.save()
            self.save_m2m()
        return user



# Form Model SportsEquipment

class SportsEquipmentForm(ModelForm):
    class Meta:
        model = SportsEquipment
        fields = "__all__"



# Form Model Exercise

class ExerciseForm(ModelForm):
    class Meta:
        model = Exercise
        fields = "__all__"



# Form Model ExerciseSet

class ExerciseSetForm(ModelForm):
    class Meta:
        model = ExerciseSet
        fields = "__all__"



# Form Model ExercisePlan

class ExercisePlanForm(ModelForm):
    class Meta:
        model = ExercisePlan
        fields = "__all__"



# Form Model ExerciseDay

class ExerciseDayForm(ModelForm):
    class Meta:
        model = ExerciseDay
        fields = "__all__"



# Form Model WorkoutGroup

class WorkoutGroupForm(ModelForm):
    class Meta:
        model = WorkoutGroup
        fields = "__all__"
