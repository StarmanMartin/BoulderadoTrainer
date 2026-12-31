from sdc_user.forms import SdcUserPassword
from sdc_user.mails import send_confirm_email
from sdc_user.widgets import ReadOnlyPassword

from main_app.models import WorkoutGroup
from main_app.models import ExercisePlan
from main_app.models import ExerciseDay
from main_app.models import ExerciseSet
from main_app.models import Exercise
from main_app.models import ClimbingExercises
from main_app.models import SportsEquipment
from main_app.models import UserSettings
from main_app.models import Gym
from main_app.models import SdcUser
from django.forms.models import ModelForm
from django import forms
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.password_validation import password_validators_help_text_html, validate_password

from sdc_tools.widgets import SearchableSelect


class SdcUserCreationForm(ModelForm):
    password1 = forms.CharField(label=_('Password'), widget=forms.PasswordInput,
                                help_text=password_validators_help_text_html())
    password2 = forms.CharField(label=_('Confirm password'), widget=forms.PasswordInput)

    class Meta:
        model = SdcUser
        fields = ("email", "main_gym", "account_number")
        widgets = {
            "main_gym": SearchableSelect(choices=Gym),
        }

    def clean_password1(self):
        password1 = self.cleaned_data.get("password1")
        validate_password(password1, user=SdcUser(email=self.cleaned_data.get("email", "")))
        return password1

    def clean_password2(self):
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError(_('Passwords do not match.'))
        return password2

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        if commit:
            user.save()
            send_confirm_email(user)
        return user


class SdcUserChangeForm(forms.ModelForm):
    # Only shows the link to the password form. Never add "password" or "is_confirmed" to Meta.fields: the client
    # could then set them directly.
    password = forms.Field(label=_('Password'), widget=ReadOnlyPassword(), required=False)

    class Meta:
        model = SdcUser
        fields = ("email", "main_gym", "account_number")
        widgets = {
            "main_gym": SearchableSelect(choices=Gym),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.is_confirmed:
            self.fields['password'].widget.user = self.instance
        else:
            del self.fields['password']

    def save(self, commit=True):
        email_changed = 'email' in self.changed_data
        user = super().save(commit=False)
        if email_changed:
            user.email_confirmed = False
        if commit:
            user.save()
            if email_changed:
                send_confirm_email(user)
        return user


class SdcUserPasswordForm(SdcUserPassword):
    """SDC's form has fixed English texts."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password_old'].label = _('Current password')
        self.fields['password1'].label = _('New password')
        self.fields['password2'].label = _('Confirm password')

    def clean_password_old(self):
        try:
            return super().clean_password_old()
        except forms.ValidationError:
            raise forms.ValidationError(_('The current password is wrong.'))

    def clean_password2(self):
        try:
            return super().clean_password2()
        except forms.ValidationError:
            raise forms.ValidationError(_('Passwords do not match.'))


# Form Model Gym

class GymForm(ModelForm):
    class Meta:
        model = Gym
        exclude = "__all__"


# Form Model UserSettings

class UserSettingsForm(ModelForm):
    # Changes of these fields change the planned workouts.
    PLAN_FIELDS = {'bouldering_grade', 'climbing_grade', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday',
                   'saturday', 'sunday', 'equipment'}

    class Meta:
        model = UserSettings
        exclude = ('user', 'workout_plan', 'workout_points')
        widgets = {
            "gyms": SearchableSelect(choices=Gym, multiple=True),
            "equipment": SearchableSelect(choices=SportsEquipment, multiple=True),
        }

    def clean(self):
        super(UserSettingsForm, self).clean()

    def save(self, commit=True):
        userSettings = super().save(commit=False)
        if commit:
            if userSettings.pk is None:
                userSettings.save()
            # The equipment has to be stored before save() makes the open calendars load and plan again.
            self.save_m2m()
            if not self.PLAN_FIELDS.isdisjoint(self.changed_data):
                userSettings.replan()
            userSettings.save()
        return userSettings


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


# Form Model ExerciseDay

class ExerciseDayForm(ModelForm):
    class Meta:
        model = ExerciseDay
        fields = "__all__"


# Form Model ExercisePlan

class ExercisePlanForm(ModelForm):
    class Meta:
        model = ExercisePlan
        fields = "__all__"


# Form Model WorkoutGroup

class WorkoutGroupForm(ModelForm):
    class Meta:
        model = WorkoutGroup
        fields = "__all__"


# Form Model ClimbingExercises

class ClimbingExercisesForm(ModelForm):
    class Meta:
        model = ClimbingExercises
        fields = "__all__"
