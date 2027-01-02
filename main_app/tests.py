import json
import math
import re
from datetime import UTC, date, datetime, timedelta
from importlib import import_module
from pathlib import Path
from unittest import mock

from asgiref.sync import async_to_sync
from channels.testing import WebsocketCommunicator
from django.apps import apps
from django.contrib.auth.hashers import make_password
from django.core import mail
from django.core.management import call_command
from django.db import connection
from django.template.loader import render_to_string
from django.test import SimpleTestCase, TestCase, TransactionTestCase
from django.test.utils import CaptureQueriesContext
from django.utils import translation
from django.utils.translation import trans_real

from .forms import SdcUserChangeForm, SdcUserCreationForm, SdcUserPasswordForm, UserSettingsForm
from .management.commands.pattern_seed import fill_pattern
from .management.commands.test_seed import fill_gyms
from .models import SdcUser as User, ClimbingDate, ClimbingExercises, Gym, UserSettings, ExerciseDay, ExercisePlan, ExerciseSet, FONT_GRADES_CHOICES, MAX_POINTS, \
    FONT_GRADES, SportsEquipment, WorkoutLog, WorkoutPattern, WorkoutProgress, WorkoutSource, Exercise
from django.utils import timezone

from sdc_core.sdc_extentions.search import handle_search_form

from .options import AMOUNT_LIMITS, MAX_TOTAL, MAX_WARM_COOL_ROUNDS, MIN_CANDIDATES, TIME_CHOICES, UIAA_GRADES


class UserTestCase(TestCase):
    def setUp(self):
        fill_gyms()
        fill_pattern()
        # Create a test user
        self.user = User.objects.create_user(
            email="test@example.com",
            password="securepassword123",
            account_number='1234qweR!',
            main_gym_id = 1
        )

        self.settings = UserSettings.objects.get(user=self.user)

        self.settings.monday='home'
        self.settings.tuesday='home'
        self.settings.wednesday='gym'
        self.settings.thursday='home'
        self.settings.friday='gym'
        self.settings.save()

        today = timezone.localtime()
        last_monday = today - timedelta(days=today.weekday())
        print(last_monday)

        ep = ExerciseDay.objects.create(user=self.user, days=0, planed_date=last_monday, start_time=last_monday)
        ExercisePlan.objects.create(plan=ep, strain='a', e_type='e')

    def test_user_creation(self):
        """Ensure the user is created correctly."""
        self.assertTrue(self.user.check_password("securepassword123"))
        self.assertEqual(self.user.email, "test@example.com")

    def test_login(self):
        """Test logging in with the test client."""
        login_successful = self.client.login(
            username="test@example.com",
            password="securepassword123",
        )
        self.assertTrue(login_successful)

    def test_points(self):
        """The points grow evenly with the better of the two grades."""
        self.settings.climbing_grade = -1
        for idx, name in FONT_GRADES_CHOICES:
            self.settings.bouldering_grade = idx
            self.settings.calculate_points()
            self.assertEqual(self.settings.workout_points, math.ceil(MAX_POINTS * (idx + 1) / len(FONT_GRADES)), name)
        self.assertEqual(self.settings.workout_points, MAX_POINTS)
        self.settings.bouldering_grade = -1
        self.settings.climbing_grade = len(UIAA_GRADES) - 1
        self.settings.calculate_points()
        self.assertEqual(self.settings.workout_points, MAX_POINTS)

    def test_week(self):
        """Test the points calculation."""
        self.settings.organize_week()
        self.settings.save()
        self.assertEqual(self.settings.workout_plan, '0.8:m,e,+,a,-,_,_')

    def test_plan_day(self):
        """A day gets a warmup, a main set and a cooldown, with whole rounds of the pattern."""
        ed: ExerciseDay = self.settings.plan_day(0)
        plan = ed.day_plan.get()
        self.assertEqual([s.set_type for s in plan.sets], ['warm', 'main', 'cool'])
        for exercise_set in plan.sets:
            pattern = exercise_set.pattern
            rounds, rest = divmod(exercise_set.exercises.count(), pattern.number_of_exercises)
            self.assertEqual(rest, 0)
            if exercise_set.set_type == 'main':
                self.assertGreaterEqual(rounds, 2)
            else:
                self.assertEqual(rounds, min(len(pattern.repetition_list), MAX_WARM_COOL_ROUNDS))

    def test_amounts_stay_within_limits(self):
        for bouldering, climbing in ((-1, -1), (3, 3), (14, 14), (27, 29)):
            self.settings.bouldering_grade, self.settings.climbing_grade = bouldering, climbing
            self.settings.save()
            for _ in range(5):
                ExerciseDay.objects.filter(user=self.user, planed_date__gte=timezone.localdate()).delete()
                for exercise_set in self.settings.plan_day(0).day_plan.get().sets:
                    for element in exercise_set.exercises.all():
                        minimum, maximum, _scale = AMOUNT_LIMITS[exercise_set.set_type][element.mode]
                        self.assertTrue(minimum <= element.amount <= maximum,
                                        f'{exercise_set.set_type} {element.exercise}: {element.amount}')

    def test_better_users_get_more_rounds(self):
        rounds = [ExerciseSet.number_of_rounds(4, points, 'main') for points in (0, MAX_POINTS // 2, MAX_POINTS)]
        self.assertEqual(rounds, sorted(rounds))
        self.assertLess(rounds[0], rounds[-1])
        self.assertLess(ExerciseSet.number_of_rounds(4, MAX_POINTS, 'main', short=True), rounds[-1])

    def test_every_training_day_has_a_workout(self):
        """'+' (climbing and workout, Wednesday) and 'a' (single day at home, Thursday) take turns in type."""
        self.assertEqual(self.settings.workout_plan, '0.8:m,e,+,a,-,_,_')
        monday = timezone.localdate() + timedelta(days=7 - timezone.localdate().weekday())
        plans = [self.settings.plan_day(monday + timedelta(days=i)) for i in range(7)]
        self.assertEqual([None if day is None else [p.e_type for p in day.day_plan.all()] for day in plans],
                         [['m'], ['e'], ['m'], ['e'], [], None, None])

    def save_settings(self, **changes):
        fields = ('bouldering_grade', 'climbing_grade', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday',
                  'saturday', 'sunday')
        settings = UserSettings.objects.get(user=self.user)
        form = UserSettingsForm({**{f: getattr(settings, f) for f in fields}, **changes}, instance=settings)
        self.assertTrue(form.is_valid(), form.errors)
        form.save()

    def test_settings_keep_past_days(self):
        today = timezone.localdate()
        days = [ExerciseDay.objects.get_or_create(user=self.user, planed_date=today + timedelta(days=i),
                                                  defaults={'days': 0})[0].pk for i in (-30, 0, 3)]
        exists = lambda: [ExerciseDay.objects.filter(pk=pk).exists() for pk in days]
        self.save_settings(gyms=[1])
        self.assertEqual(exists(), [True, True, True])
        self.save_settings(sunday='home')
        self.assertEqual(exists(), [True, False, False])
        self.assertEqual(UserSettings.objects.get(user=self.user).workout_plan.split(',')[-1], 'e')

    def test_calendar_does_not_plan_past_days(self):
        ExerciseDay.objects.all().delete()
        UserSettings.render(UserSettings.SdcMeta.html_detail_template, {'instance': self.settings})
        self.assertFalse(ExerciseDay.objects.filter(planed_date__lt=timezone.localdate()).exists())
        self.assertTrue(ExerciseDay.objects.exists())

    def test_gym_search(self):
        def search(text):
            return list(handle_search_form(Gym.objects.all(), Gym.SearchForm({'search': text}))['instances'])

        gym = Gym.objects.get(name='Summit Lab')
        self.assertEqual(search('Summit Lab'), [gym])
        self.assertIn(gym, search(gym.city))

    def test_single_exercise(self):
        for idx, grade in enumerate(UIAA_GRADES):
            points_climb = math.ceil(MAX_POINTS * (idx + 1) / len(UIAA_GRADES))
            np = WorkoutPattern.objects.get(id=3).get_normalized_pattern(points_climb)
            np_min = min(*np)
            np_max = max(*np)
            mid_intensity_factor = math.floor(((idx+1)/len(UIAA_GRADES) ) * 10)
            min_intensity, max_intensity = max(0, mid_intensity_factor - 1), min(11, mid_intensity_factor + 2)
            all_e = Exercise.objects.filter(intensity_factor__gt=min_intensity, intensity_factor__lt=max_intensity,
                                            e_type__in=['r', 's'], main=True)
            for e in all_e:
                amount_min = math.ceil(np_min / e.points())
                amount_max = math.ceil(np_max / e.points())
                #t = '    '
                #print(f"{t*4}if grade == '{grade}' and e.name_de == '{e.name_de}':\n{t*5}assert amount_min == {amount_min}\n{t*5}assert amount_max == {amount_max}\n")
                if grade == 'III' and e.name_de == 'Beckenheben':
                    assert amount_min == 11
                    assert amount_max == 32

                if grade == 'III' and e.name_de == 'Kniebeuge am Stuhl':
                    assert amount_min == 11
                    assert amount_max == 32

                if grade == 'IV-' and e.name_de == 'Beckenheben':
                    assert amount_min == 14
                    assert amount_max == 42

                if grade == 'IV-' and e.name_de == 'Kniebeuge am Stuhl':
                    assert amount_min == 14
                    assert amount_max == 42

                if grade == 'IV' and e.name_de == 'Beckenheben':
                    assert amount_min == 18
                    assert amount_max == 53

                if grade == 'IV' and e.name_de == 'Kniebeuge am Stuhl':
                    assert amount_min == 18
                    assert amount_max == 53

                if grade == 'IV+' and e.name_de == 'Liegestütze auf den Knien':
                    assert amount_min == 14
                    assert amount_max == 42

                if grade == 'IV+' and e.name_de == 'Hohes Knieheben':
                    assert amount_min == 14
                    assert amount_max == 42

                if grade == 'IV+' and e.name_de == 'Beckenheben':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'IV+' and e.name_de == 'Hampelmänner':
                    assert amount_min == 14
                    assert amount_max == 42

                if grade == 'IV+' and e.name_de == 'Kniebeuge am Stuhl':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'IV+' and e.name_de == 'Kniebeugen':
                    assert amount_min == 14
                    assert amount_max == 42

                if grade == 'IV+' and e.name_de == 'Crunches':
                    assert amount_min == 14
                    assert amount_max == 42

                if grade == 'V-' and e.name_de == 'Liegestütze auf den Knien':
                    assert amount_min == 17
                    assert amount_max == 49

                if grade == 'V-' and e.name_de == 'Hohes Knieheben':
                    assert amount_min == 17
                    assert amount_max == 49

                if grade == 'V-' and e.name_de == 'Beckenheben':
                    assert amount_min == 25
                    assert amount_max == 73

                if grade == 'V-' and e.name_de == 'Hampelmänner':
                    assert amount_min == 17
                    assert amount_max == 49

                if grade == 'V-' and e.name_de == 'Kniebeuge am Stuhl':
                    assert amount_min == 25
                    assert amount_max == 73

                if grade == 'V-' and e.name_de == 'Kniebeugen':
                    assert amount_min == 17
                    assert amount_max == 49

                if grade == 'V-' and e.name_de == 'Crunches':
                    assert amount_min == 17
                    assert amount_max == 49

                if grade == 'V' and e.name_de == 'Liegestütze auf den Knien':
                    assert amount_min == 19
                    assert amount_max == 56

                if grade == 'V' and e.name_de == 'Hohes Knieheben':
                    assert amount_min == 19
                    assert amount_max == 56

                if grade == 'V' and e.name_de == 'Beckenheben':
                    assert amount_min == 28
                    assert amount_max == 84

                if grade == 'V' and e.name_de == 'Hampelmänner':
                    assert amount_min == 19
                    assert amount_max == 56

                if grade == 'V' and e.name_de == 'Kniebeuge am Stuhl':
                    assert amount_min == 28
                    assert amount_max == 84

                if grade == 'V' and e.name_de == 'Kniebeugen':
                    assert amount_min == 19
                    assert amount_max == 56

                if grade == 'V' and e.name_de == 'Crunches':
                    assert amount_min == 19
                    assert amount_max == 56

                if grade == 'V+' and e.name_de == 'Liegestütze auf den Knien':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'V+' and e.name_de == 'Hohes Knieheben':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'V+' and e.name_de == 'Hampelmänner':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'V+' and e.name_de == 'Kniebeugen':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'V+' and e.name_de == 'Superman':
                    assert amount_min == 16
                    assert amount_max == 47

                if grade == 'V+' and e.name_de == 'Tiefe Kniebeuge':
                    assert amount_min == 16
                    assert amount_max == 47

                if grade == 'V+' and e.name_de == 'Ausfallschritte':
                    assert amount_min == 16
                    assert amount_max == 47

                if grade == 'V+' and e.name_de == 'Sit-ups':
                    assert amount_min == 16
                    assert amount_max == 47

                if grade == 'V+' and e.name_de == 'Crunches':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'V+' and e.name_de == 'Plank':
                    assert amount_min == 16
                    assert amount_max == 47

                if grade == 'VI-' and e.name_de == 'Liegestütze auf den Knien':
                    assert amount_min == 24
                    assert amount_max == 70

                if grade == 'VI-' and e.name_de == 'Hohes Knieheben':
                    assert amount_min == 24
                    assert amount_max == 70

                if grade == 'VI-' and e.name_de == 'Hampelmänner':
                    assert amount_min == 24
                    assert amount_max == 70

                if grade == 'VI-' and e.name_de == 'Kniebeugen':
                    assert amount_min == 24
                    assert amount_max == 70

                if grade == 'VI-' and e.name_de == 'Superman':
                    assert amount_min == 18
                    assert amount_max == 53

                if grade == 'VI-' and e.name_de == 'Tiefe Kniebeuge':
                    assert amount_min == 18
                    assert amount_max == 53

                if grade == 'VI-' and e.name_de == 'Ausfallschritte':
                    assert amount_min == 18
                    assert amount_max == 53

                if grade == 'VI-' and e.name_de == 'Sit-ups':
                    assert amount_min == 18
                    assert amount_max == 53

                if grade == 'VI-' and e.name_de == 'Crunches':
                    assert amount_min == 24
                    assert amount_max == 70

                if grade == 'VI-' and e.name_de == 'Plank':
                    assert amount_min == 18
                    assert amount_max == 53

                if grade == 'VI' and e.name_de == 'Liegestütze auf den Knien':
                    assert amount_min == 26
                    assert amount_max == 77

                if grade == 'VI' and e.name_de == 'Hohes Knieheben':
                    assert amount_min == 26
                    assert amount_max == 77

                if grade == 'VI' and e.name_de == 'Hampelmänner':
                    assert amount_min == 26
                    assert amount_max == 77

                if grade == 'VI' and e.name_de == 'Kniebeugen':
                    assert amount_min == 26
                    assert amount_max == 77

                if grade == 'VI' and e.name_de == 'Superman':
                    assert amount_min == 20
                    assert amount_max == 58

                if grade == 'VI' and e.name_de == 'Tiefe Kniebeuge':
                    assert amount_min == 20
                    assert amount_max == 58

                if grade == 'VI' and e.name_de == 'Ausfallschritte':
                    assert amount_min == 20
                    assert amount_max == 58

                if grade == 'VI' and e.name_de == 'Sit-ups':
                    assert amount_min == 20
                    assert amount_max == 58

                if grade == 'VI' and e.name_de == 'Crunches':
                    assert amount_min == 26
                    assert amount_max == 77

                if grade == 'VI' and e.name_de == 'Plank':
                    assert amount_min == 20
                    assert amount_max == 58

                if grade == 'VI+' and e.name_de == 'Superman':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'VI+' and e.name_de == 'Tiefe Kniebeuge':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'VI+' and e.name_de == 'Ausfallschritte':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'VI+' and e.name_de == 'Sit-ups':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'VI+' and e.name_de == 'Plank':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'VI+' and e.name_de == 'Bank-Dips':
                    assert amount_min == 17
                    assert amount_max == 50

                if grade == 'VI+' and e.name_de == 'Split Squat':
                    assert amount_min == 17
                    assert amount_max == 50

                if grade == 'VII-' and e.name_de == 'Superman':
                    assert amount_min == 23
                    assert amount_max == 68

                if grade == 'VII-' and e.name_de == 'Tiefe Kniebeuge':
                    assert amount_min == 23
                    assert amount_max == 68

                if grade == 'VII-' and e.name_de == 'Ausfallschritte':
                    assert amount_min == 23
                    assert amount_max == 68

                if grade == 'VII-' and e.name_de == 'Sit-ups':
                    assert amount_min == 23
                    assert amount_max == 68

                if grade == 'VII-' and e.name_de == 'Plank':
                    assert amount_min == 23
                    assert amount_max == 68

                if grade == 'VII-' and e.name_de == 'Bank-Dips':
                    assert amount_min == 19
                    assert amount_max == 55

                if grade == 'VII-' and e.name_de == 'Split Squat':
                    assert amount_min == 19
                    assert amount_max == 55

                if grade == 'VII' and e.name_de == 'Superman':
                    assert amount_min == 25
                    assert amount_max == 73

                if grade == 'VII' and e.name_de == 'Tiefe Kniebeuge':
                    assert amount_min == 25
                    assert amount_max == 73

                if grade == 'VII' and e.name_de == 'Ausfallschritte':
                    assert amount_min == 25
                    assert amount_max == 73

                if grade == 'VII' and e.name_de == 'Sit-ups':
                    assert amount_min == 25
                    assert amount_max == 73

                if grade == 'VII' and e.name_de == 'Plank':
                    assert amount_min == 25
                    assert amount_max == 73

                if grade == 'VII' and e.name_de == 'Bank-Dips':
                    assert amount_min == 20
                    assert amount_max == 59

                if grade == 'VII' and e.name_de == 'Split Squat':
                    assert amount_min == 20
                    assert amount_max == 59

                if grade == 'VII+' and e.name_de == 'Liegestütz':
                    assert amount_min == 18
                    assert amount_max == 53

                if grade == 'VII+' and e.name_de == 'Bank-Dips':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'VII+' and e.name_de == 'Split Squat':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'VIII-' and e.name_de == 'Liegestütz':
                    assert amount_min == 19
                    assert amount_max == 56

                if grade == 'VIII-' and e.name_de == 'Bank-Dips':
                    assert amount_min == 23
                    assert amount_max == 67

                if grade == 'VIII-' and e.name_de == 'Split Squat':
                    assert amount_min == 23
                    assert amount_max == 67

                if grade == 'VIII' and e.name_de == 'Liegestütz':
                    assert amount_min == 20
                    assert amount_max == 60

                if grade == 'VIII' and e.name_de == 'Bank-Dips':
                    assert amount_min == 24
                    assert amount_max == 71

                if grade == 'VIII' and e.name_de == 'Split Squat':
                    assert amount_min == 24
                    assert amount_max == 71

                if grade == 'VIII+' and e.name_de == 'Liegestütz':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'VIII+' and e.name_de == 'Klimmzug (Stange)':
                    assert amount_min == 18
                    assert amount_max == 54

                if grade == 'IX-' and e.name_de == 'Liegestütz':
                    assert amount_min == 22
                    assert amount_max == 66

                if grade == 'IX-' and e.name_de == 'Klimmzug (Stange)':
                    assert amount_min == 19
                    assert amount_max == 57

                if grade == 'IX' and e.name_de == 'Liegestütz':
                    assert amount_min == 24
                    assert amount_max == 70

                if grade == 'IX' and e.name_de == 'Klimmzug (Stange)':
                    assert amount_min == 20
                    assert amount_max == 60

                if grade == 'IX+' and e.name_de == 'Klimmzug (Stange)':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'X-' and e.name_de == 'Klimmzug (Stange)':
                    assert amount_min == 22
                    assert amount_max == 66

                if grade == 'X' and e.name_de == 'Klimmzug (Stange)':
                    assert amount_min == 23
                    assert amount_max == 69


class SdcIntegrationTestCase(TransactionTestCase):
    """Behaviour that depends on the SDC version."""

    def test_socket_disconnect_keeps_unconfirmed_users(self):
        """SDC calls SdcMeta.on_disconnected with all rows of the socket's filter: it must not delete users."""
        from BoulderadoTrainer.asgi import application

        User.objects.create_superuser(email="admin@example.com", password="x")
        User.objects.create_user(email="user@example.com", password="x", account_number="2")

        async def connect_and_leave():
            socket = WebsocketCommunicator(application, "/sdc_ws/model/SdcUser",
                                           headers=[(b"origin", b"http://testserver")])
            connected, _ = await socket.connect()
            self.assertTrue(connected)
            await socket.send_to(text_data=json.dumps(
                {"event": "model", "event_type": "connect", "event_id": "1", "args": {"model_query": {}}}))
            self.assertFalse(json.loads(await socket.receive_from())["is_error"])
            await socket.disconnect()

        async_to_sync(connect_and_leave)()
        self.assertEqual(User.objects.count(), 2)

    def test_run_workout_template(self):
        self.assertIn("text-count-down", render_to_string("main_app/sdc/run_workout.html", {"plan": None}))


def model_socket(model, event_type, user=None, **args):
    """Sends one request over the model socket, like the client does. Returns the answer."""
    from channels.routing import URLRouter
    from BoulderadoTrainer.routing import websocket_urlpatterns
    from django.contrib.auth.models import AnonymousUser
    from django.contrib.sessions.backends.db import SessionStore

    async def request():
        socket = WebsocketCommunicator(URLRouter(websocket_urlpatterns), f"/sdc_ws/model/{model}")
        socket.scope.update(user=user or AnonymousUser(), session=SessionStore())
        await socket.connect()
        await socket.send_to(text_data=json.dumps(
            {"event": "model", "event_type": event_type, "event_id": "1", "args": {"model_query": {}, **args}}))
        answer = json.loads(await socket.receive_from())
        await socket.disconnect()
        return answer

    return async_to_sync(request)()


class PermissionTestCase(TransactionTestCase):
    """What the model sockets allow: the client can send any request, so the server has to refuse."""

    def setUp(self):
        self.gym = Gym.objects.create(name="Gym", url="http://example.com", street="s", city="c", postal_code="1",
                                      country="d")
        self.admin = User.objects.create_superuser(email="admin@example.com", password="x")
        self.user = self.create_user("user@example.com", "2")
        self.other = self.create_user("other@example.com", "3")

    def create_user(self, email, account_number):
        return User.objects.create_user(email=email, password="x", account_number=account_number, main_gym=self.gym,
                                        is_confirmed=True)

    def loaded_pks(self, model, user=None):
        answer = model_socket(model, "load", user)
        return None if answer["is_error"] else [row["pk"] for row in json.loads(answer["args"]["data"])]

    def user_data(self, user, **changes):
        return {"email": user.email, "account_number": user.account_number, "main_gym": self.gym.pk, **changes}

    def test_anonymous(self):
        for model in ("SdcUser", "UserSettings", "ExerciseDay", "ExercisePlan", "ExerciseSet", "WorkoutGroup"):
            self.assertIsNone(self.loaded_pks(model), model)
        self.assertEqual(self.loaded_pks("Gym"), [self.gym.pk])

        self.assertTrue(model_socket("SdcUser", "delete", pk=self.user.pk)["is_error"])
        self.assertTrue(model_socket("Gym", "delete", pk=self.gym.pk)["is_error"])
        self.assertTrue(model_socket("SdcUser", "save", pk=self.user.pk,
                                     data=self.user_data(self.user, email="evil@example.com"))["is_error"])
        self.user.refresh_from_db()
        self.assertEqual(self.user.email, "user@example.com")
        self.assertTrue(Gym.objects.filter(pk=self.gym.pk).exists())

    def test_only_own_rows(self):
        for user in (self.user, self.other):
            day = ExerciseDay.objects.create(user=user, days=0, planed_date=date(2026, 1, 5))
            ExercisePlan.objects.create(plan=day, strain="a", e_type="e")
        self.assertEqual(self.loaded_pks("SdcUser", self.user), [self.user.pk])
        self.assertEqual(self.loaded_pks("UserSettings", self.user), [self.user.settings.pk])
        self.assertEqual(self.loaded_pks("ExerciseDay", self.user), [ExerciseDay.objects.get(user=self.user).pk])
        self.assertEqual(self.loaded_pks("ExercisePlan", self.user),
                         [ExercisePlan.objects.get(plan__user=self.user).pk])

        settings = {"bouldering_grade": 7, "climbing_grade": 3, "monday": "no", "tuesday": "no", "wednesday": "no",
                    "thursday": "no", "friday": "no", "saturday": "no", "sunday": "no"}
        self.assertTrue(model_socket("UserSettings", "save", self.user, pk=self.other.settings.pk,
                                     data=settings)["is_error"])
        self.assertFalse(model_socket("UserSettings", "save", self.user, pk=self.user.settings.pk,
                                      data=settings)["is_error"])
        self.assertEqual(UserSettings.objects.get(user=self.other).bouldering_grade, 3)
        self.assertEqual(UserSettings.objects.get(user=self.user).bouldering_grade, 7)

    def test_users_cannot_delete(self):
        self.assertTrue(model_socket("SdcUser", "delete", self.user, pk=self.user.pk)["is_error"])
        self.assertTrue(model_socket("ExerciseDay", "delete", self.user, pk=1)["is_error"])

    def test_superuser(self):
        self.assertEqual(len(self.loaded_pks("SdcUser", self.admin)), 3)

    def test_registration(self):
        data = {"email": "new@example.com", "account_number": "9", "main_gym": self.gym.pk,
                "password1": "climb-Hard-42", "password2": "climb-Hard-42", "is_confirmed": True,
                "is_superuser": True}
        self.assertFalse(model_socket("SdcUser", "create", data=data)["is_error"])
        user = User.objects.get(email="new@example.com")
        self.assertFalse(user.is_confirmed or user.is_superuser)

        url = "/sdc_view/main_app/register_c"
        call = {"_method": "sdc_server_call", "_sdc_func_name": "confirm_registration", "data": "{}"}
        self.client.post(url, call)
        self.client.force_login(user)
        self.client.post(url, call)
        user.refresh_from_db()
        self.assertTrue(user.is_confirmed)


class UserFormTestCase(TestCase):
    def setUp(self):
        self.gym = Gym.objects.create(name="Gym", url="http://example.com", street="s", city="c", postal_code="1",
                                      country="d")
        self.user = User.objects.create_user(email="user@example.com", password="climb-Hard-42", account_number="2",
                                             main_gym=self.gym, is_confirmed=True)

    def change(self, **data):
        form = SdcUserChangeForm({"email": self.user.email, "account_number": "2", "main_gym": self.gym.pk, **data},
                                 instance=User.objects.get(pk=self.user.pk))
        self.assertTrue(form.is_valid(), form.errors)
        form.save()
        self.user.refresh_from_db()

    def test_password_and_flags_cannot_be_set(self):
        User.objects.filter(pk=self.user.pk).update(is_confirmed=False)
        self.change(password=make_password("stolen"), is_confirmed=True, is_superuser=True)
        self.assertTrue(self.user.check_password("climb-Hard-42"))
        self.assertFalse(self.user.is_confirmed or self.user.is_superuser)

    def test_profile_of_confirmed_user_is_saved(self):
        self.change(account_number="77")
        self.assertEqual(self.user.account_number, "77")
        self.assertTrue(self.user.check_password("climb-Hard-42"))
        self.assertEqual(len(mail.outbox), 0)

    def test_new_email_has_to_be_confirmed(self):
        User.objects.filter(pk=self.user.pk).update(email_confirmed=True)
        self.change(email="new@example.com")
        self.assertFalse(self.user.email_confirmed)
        self.assertEqual(mail.outbox[0].to, ["new@example.com"])

    def test_weak_password_is_refused(self):
        for password, valid in (("1", False), ("password", False), ("climb-Hard-42", True)):
            form = SdcUserCreationForm({"email": "new@example.com", "account_number": "9", "main_gym": self.gym.pk,
                                        "password1": password, "password2": password})
            self.assertEqual(form.is_valid(), valid, password)


class WorkoutLogTestCase(TestCase):
    def setUp(self):
        gym = Gym.objects.create(name="Gym", url="http://example.com", street="s", city="c", postal_code="1",
                                 country="d")
        self.user, self.other = [
            User.objects.create_user(email=f"{name}@example.com", password="x", account_number=name, main_gym=gym,
                                     is_confirmed=True) for name in ("user", "other")]
        self.today = timezone.localdate()
        self.plan = self.create_plan(self.user, self.today)
        self.client.force_login(self.user)

    def create_plan(self, user, day):
        exercise_day = ExerciseDay.objects.create(user=user, days=0, planed_date=day)
        return ExercisePlan.objects.create(e_type='e', strain='a', plan=exercise_day)

    def save_workout(self, plan, **data):
        return self.client.post(f"/sdc_view/main_app/run_workout/{plan.pk}", {
            "_method": "sdc_server_call", "_sdc_func_name": "save_workout",
            "data": json.dumps({"plan_id": plan.pk, "duration": 600, **data})}).status_code

    def test_save_and_rate(self):
        self.assertEqual(self.save_workout(self.plan, rating=None), 200)
        log = WorkoutLog.objects.get()
        self.assertEqual((log.user, log.date, log.duration, log.rating), (self.user, self.today, 600, None))
        self.assertEqual(self.save_workout(self.plan, rating=1), 200)
        self.save_workout(self.plan, duration=10 ** 9)
        log = WorkoutLog.objects.get()
        self.assertEqual((log.duration, log.rating), (WorkoutLog.MAX_DURATION, 1))

    def test_refused(self):
        self.assertEqual(self.save_workout(self.create_plan(self.other, self.today)), 403)
        self.assertEqual(self.save_workout(self.plan, rating=5), 403)
        self.assertEqual(self.save_workout(self.plan, duration="abc"), 403)
        self.client.logout()
        self.save_workout(self.plan)
        self.assertFalse(WorkoutLog.objects.exists())

    def call(self, plan, name, **data):
        return self.client.post(f"/sdc_view/main_app/run_workout/{plan.pk}", {
            "_method": "sdc_server_call", "_sdc_func_name": name, "data": json.dumps({"plan_id": plan.pk, **data})})

    def test_resume(self):
        def resume_link(plan):
            page = UserSettings.render(UserSettings.SdcMeta.html_detail_template,
                                       {'instance': UserSettings.objects.get(user=self.user)})
            return f'workout={plan.pk}&resume=1' in page

        tomorrow = self.create_plan(self.user, self.today + timedelta(days=1))
        self.assertFalse(resume_link(self.plan))
        for position in (1, 2):
            self.assertEqual(self.call(self.plan, "save_progress", position=position, duration=60).status_code, 200)
        self.assertTrue(resume_link(self.plan))
        self.assertIn('"position": 2', self.call(self.plan, "load_progress").content.decode())
        # Only the last workout can be resumed.
        self.call(tomorrow, "save_progress", position=1, duration=10)
        self.assertEqual((resume_link(self.plan), resume_link(tomorrow)), (False, True))
        self.assertIn('"position": 0', self.call(self.plan, "load_progress").content.decode())
        self.save_workout(tomorrow)
        self.assertFalse(WorkoutProgress.objects.exists())
        # Planning the day again removes the progress, too.
        self.call(self.plan, "save_progress", position=1, duration=10)
        self.user.settings.replan()
        self.assertFalse(WorkoutProgress.objects.exists())
        self.assertEqual(self.call(self.plan, "save_progress", position=2, duration=10).status_code, 200)

    def test_resume_refused(self):
        others = self.create_plan(self.other, self.today)
        self.assertEqual(self.call(others, "save_progress", position=1, duration=10).status_code, 403)
        self.assertEqual(self.call(others, "load_progress").status_code, 403)
        for position in (0, "1", None):
            self.assertEqual(self.call(self.plan, "save_progress", position=position, duration=10).status_code, 403)
        self.assertFalse(WorkoutProgress.objects.exists())

    def test_calendar_marks_finished_day(self):
        render_calendar = lambda: UserSettings.render(UserSettings.SdcMeta.html_detail_template,
                                                      {'instance': UserSettings.objects.get(user=self.user)})
        self.assertNotIn('is-completed', render_calendar())
        self.save_workout(self.plan)
        self.assertEqual(render_calendar().count('is-completed'), 1)

    def test_settings_keep_finished_day(self):
        tomorrow = self.create_plan(self.user, self.today + timedelta(days=1))
        self.save_workout(self.plan)
        settings = UserSettings.objects.get(user=self.user)
        fields = UserSettingsForm.PLAN_FIELDS - {'equipment'}
        form = UserSettingsForm({**{f: getattr(settings, f) for f in fields}, 'sunday': 'home', 'gyms': [1]},
                                instance=settings)
        self.assertTrue(form.is_valid(), form.errors)
        form.save()
        self.assertTrue(ExercisePlan.objects.filter(pk=self.plan.pk).exists())
        self.assertFalse(ExercisePlan.objects.filter(pk=tomorrow.pk).exists())

    def test_statistics(self):
        monday = self.today - timedelta(days=self.today.weekday())
        self.assertEqual(WorkoutLog.statistics(self.user)['streak'], 0)
        for days in (7, 8, 14, 28):  # last week, two weeks ago (twice), four weeks ago
            WorkoutLog.objects.create(user=self.user, date=monday - timedelta(days=days), duration=1200)
        WorkoutLog.objects.create(user=self.other, date=self.today, duration=60)
        stats = WorkoutLog.statistics(self.user)
        self.assertEqual((stats['streak'], stats['total'], stats['this_week']), (2, 4, 0))
        self.assertEqual([w['count'] for w in stats['weeks']], [0, 0, 0, 1, 0, 2, 1, 0])
        WorkoutLog.objects.create(user=self.user, date=self.today, duration=60)
        self.assertEqual(WorkoutLog.statistics(self.user)['streak'], 3)

    def test_stats_page(self):
        page = lambda: self.client.get("/sdc_view/main_app/stats", {"_method": "content"}).content.decode()
        self.assertIn('not finished a workout yet', page())
        self.save_workout(self.plan)
        self.assertIn('Workouts per week', page())

    def rate(self, *ratings):
        WorkoutLog.objects.filter(user=self.user).delete()
        for idx, rating in enumerate(ratings):
            WorkoutLog.objects.create(user=self.user, duration=60, rating=rating,
                                      date=self.today - timedelta(days=len(ratings) - idx))
        return WorkoutLog.extra_rounds(self.user)

    def test_extra_rounds(self):
        easy, right, hard = -1, 0, 1
        self.assertEqual(self.rate(), 0)
        self.assertEqual(self.rate(hard), 0)
        self.assertEqual(self.rate(hard, None, hard), -1)
        self.assertEqual(self.rate(hard, hard, hard), -1)
        self.assertEqual(self.rate(hard, right, hard), 0)
        self.assertEqual(self.rate(right, right), 0)
        self.assertEqual(self.rate(easy, easy), 1)
        self.assertEqual(self.rate(easy, easy, hard, hard), 0)
        self.assertEqual(self.rate(*[easy] * 20), 2)
        self.assertEqual(self.rate(*[hard] * 20), -3)

    def test_rating_plans_open_workouts_again(self):
        tomorrow = self.create_plan(self.user, self.today + timedelta(days=1))
        past = self.create_plan(self.user, self.today - timedelta(days=1))
        self.rate(1)
        self.save_workout(self.plan, rating=0)
        self.assertTrue(ExercisePlan.objects.filter(pk=tomorrow.pk).exists())
        self.save_workout(self.plan, rating=1)
        self.assertEqual(set(ExercisePlan.objects.values_list('pk', flat=True)), {past.pk, self.plan.pk})

    def test_rounds_of_planned_workout(self):
        fill_pattern()
        settings = UserSettings.objects.get(user=self.user)
        WorkoutPattern.objects.filter(main=True).exclude(repetition='1,1,1,1').update(main=False)
        normal = ExerciseSet.number_of_rounds(4, settings.workout_points, 'main')

        def rounds():
            self.plan.exerciseset_set.all().delete()
            self.plan.new_set(settings, settings.workout_points)
            main = self.plan.exerciseset_set.get(set_type='main')
            return main.exercises.count() / main.pattern.number_of_exercises

        self.assertEqual(rounds(), normal)
        self.rate(-1, -1)
        self.assertEqual(rounds(), normal + 1)
        self.rate(*[1] * 20)
        self.assertEqual(rounds(), 1)

    def test_day_changes_at_midnight_in_germany(self):
        with mock.patch('django.utils.timezone.now', return_value=datetime(2026, 7, 1, 22, 30, tzinfo=UTC)):
            self.save_workout(self.plan)
        self.assertEqual(WorkoutLog.objects.get().date, date(2026, 7, 2))


class EquipmentTestCase(TestCase):
    def setUp(self):
        fill_pattern()
        gym = Gym.objects.create(name="Gym", url="http://example.com", street="s", city="c", postal_code="1",
                                 country="d")
        self.user = User.objects.create_user(email="user@example.com", password="x", account_number="2", main_gym=gym)
        self.settings = UserSettings.objects.get(user=self.user)
        # In this range of grades pull-ups are a candidate.
        self.settings.bouldering_grade = self.settings.climbing_grade = 19
        self.settings.save()
        self.pull_up = Exercise.objects.get(name_en='Pull-up (Bar)')
        self.bar = SportsEquipment.objects.get(name_en='Pull-up bar')

    def is_available(self):
        return self.pull_up in Exercise.get_all(self.settings, 'main')

    def test_seed_twice(self):
        before = SportsEquipment.objects.count()
        fill_pattern()
        self.assertEqual(SportsEquipment.objects.count(), before)
        self.assertEqual(list(self.pull_up.equipment.all()), [self.bar])

    def test_fixture_alone(self):
        """loaddata needs nothing else, and it keeps the equipment that is already there."""
        call_command('loaddata', 'main_app/fixtures/Exercise.json', verbosity=0)
        SportsEquipment.objects.filter(pk=self.bar.pk).update(image='equipment/bar.png')
        call_command('loaddata', 'main_app/fixtures/Exercise.json', verbosity=0)
        self.assertEqual(SportsEquipment.objects.get(name_en='Pull-up bar').image, 'equipment/bar.png')
        self.assertEqual(SportsEquipment.objects.get(name_en='Pull-up bar').pk, self.bar.pk)
        before = set(SportsEquipment.objects.values_list('name_en', 'weight'))
        Exercise.objects.all().delete()
        SportsEquipment.objects.all().delete()
        call_command('loaddata', 'main_app/fixtures/Exercise.json', verbosity=0)
        self.assertEqual(set(SportsEquipment.objects.values_list('name_en', 'weight')), before)

    def test_workouts_stay_moderate(self):
        """At every grade: different exercises, and not too much of any of them."""
        day = ExerciseDay.objects.create(user=self.user, days=0, planed_date=timezone.localdate())
        for grade in range(0, len(FONT_GRADES), 3):
            self.settings.bouldering_grade = self.settings.climbing_grade = grade
            self.settings.save()
            source = WorkoutSource(self.settings)
            self.assertGreaterEqual(len(source.exercises('main')), MIN_CANDIDATES)
            for strain in 'alc':
                plan = ExercisePlan.objects.create(e_type='e', strain=strain, plan=day)
                plan.new_set(self.settings, self.settings.workout_points, source=source)
                for exercise_set in plan.sets:
                    first_round = exercise_set.repetition_iterator[0]
                    self.assertEqual(len({e.exercise_id for e in first_round}), len(first_round))
                    totals = {}
                    for element in exercise_set.exercises.all():
                        key = element.exercise_id, element.mode
                        totals[key] = totals.get(key, 0) + element.amount
                    for (_pk, mode), total in totals.items():
                        self.assertLessEqual(total, MAX_TOTAL[mode])

    def test_merge_equipment(self):
        """Migration 0021: with and without the new equipment, users keep their selection and the image stays."""
        merge = import_module('main_app.migrations.0021_merge_equipment').merge_equipment
        names = lambda: sorted(self.settings.equipment.values_list('name_en', flat=True))
        for new_exists in (True, False):
            if not new_exists:
                Exercise.objects.filter(equipment__name_en__in=['Fingerboard', 'Ab wheel']).delete()
                SportsEquipment.objects.filter(name_en__in=['Fingerboard', 'Ab wheel']).delete()
            self.settings.equipment.set([
                SportsEquipment.objects.create(name_en='Trainingsboard', image='equipment/board.jpg'),
                SportsEquipment.objects.create(name_en='Ab Wheel'), self.bar])
            for _ in range(2):
                merge(apps, None)
                self.assertEqual(names(), ['Ab wheel', 'Fingerboard', 'Pull-up bar'])
            board = SportsEquipment.objects.get(name_en='Fingerboard')
            self.assertEqual((board.name_de, board.image), ('Griffbrett', 'equipment/board.jpg'))
            self.assertFalse(SportsEquipment.objects.filter(name_en__in=['Trainingsboard', 'Ab Wheel']).exists())

    def test_no_stretches_in_warmup(self):
        """Stretches belong to the cooldown. Without equipment there are still enough exercises to warm up."""
        self.assertFalse(Exercise.objects.filter(warm=True, cool=True).exists())
        # The warmup has no window around the grade: a beginner with a heavy kettlebell gets it, too.
        self.assertFalse(Exercise.objects.filter(warm=True, intensity_factor__gt=4).exists())
        longest = max(p.number_of_exercises for p in WorkoutPattern.objects.filter(warm=True))
        self.assertGreaterEqual(Exercise.available_for(self.settings, 'warm').count(), longest)
        self.assertEqual(Exercise.available_for(self.settings, 'cool').count(), 20)

    def test_kettlebell_exercises(self):
        weights = [2, 3, 4, 5, 6, 8, 10, 12, 14, 18, 20]
        bells = SportsEquipment.objects.filter(name_en='Kettlebell').order_by('weight')
        self.assertEqual(list(bells.values_list('weight', flat=True)), weights)
        exercises = Exercise.objects.filter(name_en__startswith='Kettlebell')
        self.assertEqual(exercises.count(), 11 * len(weights))
        self.assertFalse(Exercise.available_for(self.settings, 'main').filter(pk__in=exercises).exists())
        images = set(exercises.values_list('image', flat=True))
        self.assertEqual(len(images), 11)
        for bell in bells:
            with self.subTest(weight=bell.weight):
                self.settings.equipment.set([bell])
                available = Exercise.available_for(self.settings, 'main').filter(pk__in=exercises)
                self.assertEqual(available.count(), 11)
                self.assertEqual(set(available), set(bell.exercise_set.all()))
                self.assertEqual(set(available.values_list('image', flat=True)), images)
                for exercise in available:
                    self.assertTrue(exercise.name_en.endswith(f'({bell.weight:g} kg)'))

    def test_legacy_kettlebell_selection(self):
        migrate = import_module('main_app.migrations.0023_kettlebell_weight').normalize_kettlebell
        bell = SportsEquipment.objects.get(name_en='Kettlebell', weight=10)
        legacy = SportsEquipment.objects.create(name_en='Kettlebell (10Kg)', image='equipment/bell.jpg')
        self.settings.equipment.set([legacy])
        swing = Exercise.objects.get(pk=145)
        swing.equipment.set([legacy])
        migrate(apps, None)
        self.assertEqual(self.settings.equipment.get(), bell)
        self.assertEqual(swing.equipment.get(), bell)
        bell.refresh_from_db()
        self.assertEqual(bell.image.name, 'equipment/bell.jpg')

    def test_workout_without_image(self):
        day = ExerciseDay.objects.create(user=self.user, days=0, planed_date=timezone.localdate())
        plan = ExercisePlan.objects.create(e_type='m', strain='a', plan=day)
        exercise = Exercise.objects.get(name_en='Kettlebell Swing (10 kg)')
        exercise_set = ExerciseSet.objects.create(day=plan, set_type='main', pattern=WorkoutPattern.objects.first())
        exercise_set.exercises.create(exercise=exercise, amount=10, order=0)
        User.objects.filter(pk=self.user.pk).update(is_confirmed=True)
        self.client.force_login(self.user)
        self.assertContains(self.client.get(f"/sdc_view/main_app/run_workout/{plan.pk}", {"_method": "content"}),
                            'Kettlebell Swing')

    def test_all_equipment_is_needed(self):
        without_bar = set(Exercise.get_all(self.settings, 'main'))
        self.assertNotIn(self.pull_up, without_bar)
        self.settings.equipment.add(self.bar)
        self.assertEqual(set(Exercise.get_all(self.settings, 'main')), without_bar | {self.pull_up})
        rings = SportsEquipment.objects.create(name_en='Rings')
        self.pull_up.equipment.add(rings)
        self.assertFalse(self.is_available())
        self.settings.equipment.add(rings)
        self.assertTrue(self.is_available())

    def test_fallback_respects_equipment(self):
        """Without an exercise for the grade all others are allowed, but only with the right equipment."""
        Exercise.objects.exclude(name_en__in=['Pull-up (Bar)', 'Knee push-ups']).update(main=False)
        day = ExerciseDay.objects.create(user=self.user, days=0, planed_date=timezone.localdate())
        plan = ExercisePlan.objects.create(e_type='m', strain='a', plan=day)
        ExerciseSet.create_new(self.settings, plan, 500000, 'main')
        self.assertEqual(set(plan.sets[0].exercises.values_list('exercise__name_en', flat=True)), {'Knee push-ups'})

    def test_changed_equipment_plans_again(self):
        def save(**changes):
            fields = UserSettingsForm.PLAN_FIELDS - {'equipment'}
            settings = UserSettings.objects.get(user=self.user)
            form = UserSettingsForm({**{f: getattr(settings, f) for f in fields}, 'equipment': [self.bar.pk], **changes},
                                    instance=settings)
            self.assertTrue(form.is_valid(), form.errors)
            form.save()

        days = [ExerciseDay.objects.create(user=self.user, days=0,
                                           planed_date=timezone.localdate() + timedelta(days=i)).pk for i in (-1, 1)]
        exists = lambda: [ExerciseDay.objects.filter(pk=pk).exists() for pk in days]
        save()
        self.assertEqual(list(self.settings.equipment.all()), [self.bar])
        self.assertEqual(exists(), [True, False])
        days[1] = ExerciseDay.objects.create(user=self.user, days=0,
                                             planed_date=timezone.localdate() + timedelta(days=1)).pk
        save()
        self.assertEqual(exists(), [True, True])


class TranslationCatalogTestCase(SimpleTestCase):
    """Fails for texts without a German translation, and when compilemessages was forgotten."""

    def assert_translated(self, texts, catalog):
        self.assertTrue(texts)
        self.assertEqual(sorted(text for text in texts if text not in catalog), [])

    def find(self, pattern, *globs):
        texts = set()
        for glob in globs:
            for path in Path('.').glob(glob):
                texts |= {text for _quote, text in re.findall(pattern, path.read_text(encoding='utf-8'))}
        return texts

    def test_templates_and_python(self):
        catalog = trans_real.DjangoTranslation('de')._catalog
        self.assert_translated(self.find(r"""\{% trans(?:late)? (['"])(.+?)\1""", 'templates/**/*.html',
                                         'main_app/templates/**/*.html'), catalog)
        self.assert_translated(self.find(r"""\b_\(\s*(['"])(.+?)\1\s*\)""", 'main_app/*.py'), catalog)

    def test_javascript(self):
        catalog = trans_real.DjangoTranslation('de', domain='djangojs')._catalog
        self.assert_translated(self.find(r"""gettext\((['"])(.+?)\1\)""",
                                         'main_app/Assets/src/main_app/controller/**/*.js'), catalog)


class LanguageTestCase(TransactionTestCase):
    def test_welcome_view(self):
        url = '/sdc_view/main_app/welcome_view'
        page = self.client.get(url, {'_method': 'content'}, headers={'accept-language': 'de'}).json()['html']
        self.assertIn('So funktioniert es', page)
        self.assertIn('href="/register?', page)
        self.client.force_login(User.objects.create_user(email="welcome@example.com", password="x", account_number="w"))
        page = self.client.get(url, {'_method': 'content'}).json()['html']
        self.assertIn('href="/main-view"', page)
        self.assertNotIn('href="/register?', page)

    def test_browser_language(self):
        for header, language in (('de-AT,de;q=0.9,en;q=0.8', 'de'), ('en-US', 'en'), ('fr', 'en')):
            page = self.client.get('/', headers={'accept-language': header}).content.decode()
            self.assertIn(f'<html lang="{language}">', page)

    def test_language_switch(self):
        for path in ('/~stats', '/~register~register-a~&2.model=model'):
            answer = self.client.post('/i18n/setlang/', {'language': 'de'},
                                      headers={'referer': 'http://testserver' + path})
            self.assertEqual(answer.url, 'http://testserver' + path)
        page = self.client.get('/', headers={'accept-language': 'en'}).content.decode()
        self.assertIn('<html lang="de">', page)

    def test_socket_language(self):
        """The model sockets render forms and the calendar: they need the language of the visitor, too."""
        from BoulderadoTrainer.asgi import application

        async def refused_message(*headers):
            socket = WebsocketCommunicator(application, "/sdc_ws/model/WorkoutGroup",
                                           headers=[(b"origin", b"http://testserver"), *headers])
            await socket.connect()
            await socket.send_to(text_data=json.dumps(
                {"event": "model", "event_type": "load", "event_id": "1", "args": {"model_query": {}}}))
            answer = json.loads(await socket.receive_from())
            await socket.disconnect()
            return answer["msg"]

        message = async_to_sync(refused_message)
        self.assertEqual(message(), "403 Not allowed!")
        self.assertEqual(message((b"accept-language", b"de")), "Das ist nicht erlaubt (403).")
        self.assertEqual(message((b"accept-language", b"en"), (b"cookie", b"django_language=de")),
                         "Das ist nicht erlaubt (403).")
        self.assertEqual(message(), "403 Not allowed!")

    def test_missing_german_name(self):
        equipment = SportsEquipment(name_en="Rings", name_de="", weight=None)
        exercise = Exercise(name_en="Pull-up", name_de="Klimmzug", help_text_en="Pull", help_text_de="")
        with translation.override('de'):
            self.assertEqual((equipment.name, exercise.name, exercise.help_text), ("Rings", "Klimmzug", "Pull"))

    def test_password_form(self):
        user = User(email="user@example.com", password=make_password("climb-Hard-42"))
        form = SdcUserPasswordForm({"password_old": "wrong", "password1": "climb-Hard-43", "password2": "other"},
                                   instance=user)
        with translation.override('de'):
            self.assertEqual(form.errors["password_old"], ["Das aktuelle Passwort ist falsch."])
            self.assertEqual(form.errors["password2"], ["Die Passwörter stimmen nicht überein."])
            self.assertEqual(form["password1"].label, "Neues Passwort")


class CalendarTestCase(TestCase):
    def setUp(self):
        fill_pattern()
        gym = Gym.objects.create(name="Gym", url="http://example.com", street="s", city="c", postal_code="1",
                                 country="d")
        self.user, self.other = [
            User.objects.create_user(email=f"{name}@example.com", password="x", account_number=name, main_gym=gym,
                                     is_confirmed=True) for name in ("user", "other")]
        self.settings = UserSettings.objects.get(user=self.user)
        for day in ('monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'):
            setattr(self.settings, day, 'home')
        self.settings.save()
        self.client.force_login(self.user)

    def render_calendar(self):
        return UserSettings.render(UserSettings.SdcMeta.html_detail_template,
                                   {'instance': UserSettings.objects.get(user=self.user)})

    def get_workout(self, pk):
        return self.client.get(f"/sdc_view/main_app/run_workout/{pk}", {"_method": "content"})

    def test_number_of_queries(self):
        """Not exact, but it must not grow with the number of exercises."""
        with CaptureQueriesContext(connection) as first:
            page = self.render_calendar()
        self.assertLess(len(first), 200)
        with self.assertNumQueries(7):
            self.assertEqual(self.render_calendar(), page)
        plan = ExercisePlan.objects.first()
        self.assertIn(str(plan), page)
        with CaptureQueriesContext(connection) as workout:
            self.assertEqual(self.get_workout(plan.pk).status_code, 200)
        self.assertLess(len(workout), 20)

    def test_day_planned_at_the_same_time(self):
        """Two open calendars plan the same day: the second one gets the day of the first one."""
        today = timezone.localdate()
        first = self.settings.plan_day(today)
        second = self.settings._create_day(today, WorkoutSource(self.settings))
        self.assertEqual(first, second)
        self.assertEqual(ExercisePlan.objects.count(), 1)

    def run_now(self, **data):
        return self.client.post("/sdc_view/main_app/run_now", {
            "_method": "sdc_server_call", "_sdc_func_name": "create_workout",
            "data": json.dumps({"intensity": 5, "strain": "l", "ratio": 5, **data})})

    def test_spontaneous_workout(self):
        today = timezone.localdate()
        planned = self.settings.plan_day(today).day_plan.get()
        self.assertContains(self.client.get("/sdc_view/main_app/run_now", {"_method": "content"}), 'run-now-intensity')
        self.assertEqual(self.run_now().status_code, 200)
        self.assertEqual(self.run_now(ratio=9, strain='c').status_code, 200)
        # The second one replaces the first, the planned one stays.
        plan = ExercisePlan.objects.get(is_spontaneous=True)
        self.assertEqual(set(ExerciseDay.objects.get(planed_date=today).day_plan.all()), {planned, plan})
        self.assertEqual((plan.e_type, plan.strain), ('m', 'c'))
        self.assertEqual([s.set_type for s in plan.sets], ['warm', 'main', 'cool'])
        # A finished one is history.
        WorkoutLog.objects.create(user=self.user, plan=plan, date=today, duration=60)
        self.run_now()
        self.assertEqual(ExercisePlan.objects.filter(is_spontaneous=True).count(), 2)

    def test_spontaneous_workout_on_rest_day(self):
        for day in ('monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'):
            setattr(self.settings, day, 'no')
        self.settings.save()
        self.assertNotIn('Spontaneous workout', self.render_calendar())
        self.assertEqual(self.run_now().status_code, 200)
        self.assertEqual(self.render_calendar().count('Spontaneous workout'), 1)

    def test_spontaneous_workout_uses_the_values(self):
        self.settings.equipment.set(SportsEquipment.objects.all())
        for intensity in (1, 5, 10):
            source = WorkoutSource(self.settings, intensity)
            factors = [e.intensity_factor for e in source.exercises('main')]
            self.assertGreaterEqual(len(factors), MIN_CANDIDATES)
            self.assertLessEqual(abs(sum(factors) / len(factors) - intensity), 2)
        exercises = [Exercise(name_en=str(i), strain_arms=0, endurance_to_maximum_strength=i) for i in range(11)]
        for ratio in (0, 10):
            picks = [ExerciseSet.random_pick_exercises(exercises, 'strain_arms', number_of_picks=1, ratio=ratio)[0]
                     for _ in range(300)]
            mean = sum(e.endurance_to_maximum_strength for e in picks) / 300
            self.assertLess(abs(ratio - mean), 4)

    def test_spontaneous_workout_refused(self):
        for data in ({"intensity": 0}, {"intensity": 11}, {"intensity": "5"}, {"strain": "x"}, {"ratio": -1},
                     {"ratio": 11}, {"ratio": None}):
            self.assertEqual(self.run_now(**data).status_code, 403)
        self.client.logout()
        self.run_now()
        self.assertFalse(ExercisePlan.objects.exists())

    def day_modal(self, day):
        return ExerciseDay.render(ExerciseDay.SdcMeta.html_detail_template,
                                  {'instance': ExerciseDay.objects.get(pk=day.pk)})

    def test_climbing_exercises(self):
        today = timezone.localdate()
        weekdays = ('monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday')
        self.assertIsNone(self.settings.plan_day(today).climbing_exercise)
        for setting in ('gym', 'outdoor'):
            for day in weekdays:
                setattr(self.settings, day, setting)
            self.settings.replan()
            self.settings.save()
            self.assertIn(str(dict(TIME_CHOICES)[setting]), self.render_calendar())
            days = list(ExerciseDay.objects.filter(planed_date__gte=today).order_by('planed_date'))
            self.assertGreaterEqual(len(days), 8)
            for before, day in zip([None] + days, days):
                self.assertIsNotNone(day.climbing_exercise)
                if before:
                    self.assertNotEqual(before.climbing_exercise, day.climbing_exercise)
                modal = self.day_modal(day)
                self.assertEqual(modal.count(day.climbing_exercise.title), 1)
                if day.day_plan.exists():
                    # On top of the workout: after the warmup, before the main part.
                    parts = ['Warmup:', day.climbing_exercise.title, 'Main:', 'Cooldown:']
                    self.assertEqual(sorted(parts, key=modal.index), parts)
            self.assertEqual(ExercisePlan.objects.exists(), setting == 'gym')

        # A spontaneous workout does not show it a second time.
        self.assertEqual(self.run_now().status_code, 200)
        day = ExerciseDay.objects.get(planed_date=today)
        self.assertEqual(self.day_modal(day).count(day.climbing_exercise.title), 1)
        # Without any exercise the days are planned as before.
        ClimbingExercises.objects.all().delete()
        self.settings.replan()
        self.assertIsNone(self.settings.plan_day(today + timedelta(days=1)).climbing_exercise)

    def test_climbing_exercise_fits_the_workout(self):
        source = WorkoutSource(self.settings)
        mean = lambda e_type: sum(source.climbing_exercise(timezone.localdate(), e_type).endurance_to_maximum_strength
                                  for _ in range(400)) / 400
        self.assertLess(mean('e') + 1, mean('m'))

    def test_climbing_exercise_language(self):
        self.assertEqual(ClimbingExercises.objects.count(), 6)
        exercise = ClimbingExercises.objects.get(title_en='Pyramid climbing')
        with translation.override('de'):
            self.assertEqual(exercise.title, 'Pyramidenklettern')
            self.assertIn('Touren', exercise.description)
            exercise.title_de = ''
            self.assertEqual(exercise.title, 'Pyramid climbing')

    def test_missing_workout(self):
        others = ExerciseDay.objects.create(user=self.other, days=0, planed_date=timezone.localdate())
        plan = ExercisePlan.objects.create(e_type='e', strain='a', plan=others)
        for pk in (plan.pk, 10 ** 6):
            answer = self.get_workout(pk)
            self.assertEqual(answer.status_code, 200)
            self.assertContains(answer, "This workout no longer exists")

    def test_save_workout_that_was_planned_again(self):
        pk = self.settings.plan_day(timezone.localdate()).day_plan.get().pk
        self.settings.replan()
        for rating in (None, 0):
            answer = self.client.post(f"/sdc_view/main_app/run_workout/{pk}", {
                "_method": "sdc_server_call", "_sdc_func_name": "save_workout",
                "data": json.dumps({"plan_id": pk, "duration": 600, "rating": rating})})
            self.assertEqual(answer.status_code, 200)
        log = WorkoutLog.objects.get()
        self.assertEqual((log.user, log.plan, log.rating), (self.user, None, 0))


class ClimbingDateTestCase(TransactionTestCase):
    """The model sockets need committed data."""

    def setUp(self):
        fill_pattern()
        self.main, self.selected, self.foreign = [
            Gym.objects.create(name=name, url="http://example.com", street="s", city="c", postal_code="1", country="d")
            for name in ("Main Gym", "Selected Gym", "Foreign Gym")]
        self.user, self.other = [
            User.objects.create_user(email=f"{name}@example.com", password="x", account_number=name, main_gym=gym,
                                     is_confirmed=True)
            for name, gym in (("user", self.main), ("other", self.foreign))]
        self.user.settings.gyms.add(self.selected)

    def publish(self, gym, publisher=None, **changes):
        return ClimbingDate.objects.create(**{'gym': gym, 'publisher': publisher or self.other,
                                              'date': timezone.now(), **changes})

    def calendar(self, user):
        return UserSettings.render(UserSettings.SdcMeta.html_detail_template,
                                   {'instance': UserSettings.objects.get(user=user)})

    def data(self, **changes):
        date_ = timezone.localtime() + timedelta(days=1)
        return {'gym': self.main.pk, 'date': date_.strftime('%Y-%m-%dT%H:%M'), 'boulder': True, 'climbing': False,
                'bouldering_grade': 5, 'climbing_grade': 5, **changes}

    def test_calendar_shows_dates_in_the_users_gyms(self):
        for gym in (self.main, self.selected, self.foreign):
            self.publish(gym)
        page = self.calendar(self.user)
        self.assertEqual([gym.name in page for gym in (self.main, self.selected, self.foreign)], [True, True, False])
        # Without a gym there are only the own dates.
        User.objects.filter(pk=self.other.pk).update(main_gym=None)
        self.publish(self.main, self.user)
        self.assertEqual(self.calendar(self.other).count('class="climbing-date"'), 3)
        self.assertEqual(ClimbingDate.visible_to(self.user).count(), 3)

    def test_gym_is_main_and_selected(self):
        self.user.settings.gyms.add(self.main)
        self.publish(self.main)
        self.assertEqual(self.calendar(self.user).count('class="climbing-date"'), 1)

    def test_later_and_past_dates(self):
        self.publish(self.main, date=timezone.now() - timedelta(days=8))
        self.assertNotIn('class="climbing-date"', self.calendar(self.user))
        self.assertNotIn('later-climbing-dates', self.calendar(self.user))
        self.publish(self.main, date=timezone.now() + timedelta(days=30))
        self.assertIn('later-climbing-dates', self.calendar(self.user))

    def test_publish(self):
        answer = model_socket("ClimbingDate", "create", self.user, data=self.data(
            publisher=self.other.pk, participants=[self.other.pk]))
        self.assertFalse(answer["is_error"], answer)
        # A user can publish several dates, but not in the name of others.
        self.assertFalse(model_socket("ClimbingDate", "create", self.user, data=self.data())["is_error"])
        self.assertEqual([(d.publisher, d.participants.count()) for d in ClimbingDate.objects.all()],
                         [(self.user, 0)] * 2)

    def test_publish_refused(self):
        past = (timezone.localtime() - timedelta(hours=1)).strftime('%Y-%m-%dT%H:%M')
        for changes in ({'gym': self.foreign.pk}, {'date': past}, {'date': ''}, {'boulder': False}):
            with self.subTest(changes):
                self.assertTrue(model_socket("ClimbingDate", "create", self.user, data=self.data(**changes))["is_error"])
        self.assertTrue(model_socket("ClimbingDate", "create", data=self.data())["is_error"])
        self.assertFalse(ClimbingDate.objects.exists())

    def test_form_suggests_gym_and_grades(self):
        UserSettings.objects.filter(user=self.user).update(bouldering_grade=7, climbing_grade=-1)
        html = model_socket("ClimbingDate", "create_form", User.objects.get(pk=self.user.pk))["html"]
        self.assertInHTML(f'<option value="{self.main.pk}" selected>Main Gym</option>', html)
        self.assertInHTML('<option value="7" selected>5C</option>', html)
        self.assertIn('Selected Gym', html)
        self.assertNotIn('Foreign Gym', html)

    def test_only_the_publisher_changes_a_date(self):
        climbing_date = self.publish(self.main)
        self.assertEqual(json.loads(model_socket("ClimbingDate", "load", self.user)["args"]["data"])[0]["pk"],
                         climbing_date.pk)
        model_socket("ClimbingDate", "delete", self.user, pk=climbing_date.pk)
        self.assertTrue(model_socket("ClimbingDate", "save", self.user, pk=climbing_date.pk, data=self.data())["is_error"])
        self.assertTrue(ClimbingDate.objects.filter(pk=climbing_date.pk, gym=self.main, boulder=True).exists())
        model_socket("ClimbingDate", "delete", self.other, pk=climbing_date.pk)
        self.assertFalse(ClimbingDate.objects.exists())

    def call(self, name, user, climbing_date, **data):
        self.client.force_login(user)
        return self.client.post("/sdc_view/main_app/calender_view", {
            "_method": "sdc_server_call", "_sdc_func_name": name,
            "data": json.dumps({"climbing_date": climbing_date.pk, **data})}).status_code

    def test_join_and_leave(self):
        climbing_date = self.publish(self.main, date=timezone.now() + timedelta(hours=1))
        self.assertIn('joinClimbingDate', self.calendar(self.user))
        for _ in range(2):
            self.assertEqual(self.call('join_climbing_date', self.user, climbing_date, join=True), 200)
        page = self.calendar(self.user)
        self.assertIn('Participants (2)', page)
        self.assertIn('leaveClimbingDate', page)
        # Joined dates stay visible without the gym.
        User.objects.filter(pk=self.user.pk).update(main_gym=None)
        self.assertIn('leaveClimbingDate', self.calendar(self.user))
        self.assertEqual(self.call('join_climbing_date', self.user, climbing_date, join=False), 200)
        self.assertFalse(climbing_date.participants.exists())
        self.assertNotIn('class="climbing-date"', self.calendar(self.user))

    def test_join_refused(self):
        tomorrow = timezone.now() + timedelta(days=1)
        for climbing_date in (self.publish(self.foreign, date=tomorrow), self.publish(self.main, self.user, date=tomorrow),
                              self.publish(self.main, date=timezone.now() - timedelta(minutes=1))):
            self.assertEqual(self.call('join_climbing_date', self.user, climbing_date, join=True), 403)
            self.assertFalse(climbing_date.participants.exists())

    def test_delete(self):
        climbing_date = self.publish(self.main, self.user, date=timezone.now() + timedelta(days=1))
        climbing_date.participants.add(self.other)
        self.assertIn('deleteClimbingDate', self.calendar(self.user))
        self.assertNotIn('deleteClimbingDate', self.calendar(self.other))
        self.assertEqual(self.call('delete_climbing_date', self.other, climbing_date), 403)
        self.assertEqual(self.call('delete_climbing_date', self.user, climbing_date), 200)
        self.assertFalse(ClimbingDate.objects.exists())

    def test_names_instead_of_emails(self):
        User.objects.filter(pk=self.other.pk).update(display_name='<b>Ben</b>')
        climbing_date = self.publish(self.main, description='Bring a rope\n<script>')
        climbing_date.participants.add(self.user)
        page = self.calendar(self.user)
        self.assertRegex(page, r'Participants \(2\):\s+&lt;b&gt;Ben&lt;/b&gt;, No name<')
        self.assertIn('Bring a rope<br>&lt;script&gt;', page)
        self.assertNotIn('@example.com', page)

    def test_maximum_number_of_participants(self):
        third = User.objects.create_user(email="third@example.com", password="x", account_number="third",
                                         main_gym=self.main, is_confirmed=True)
        climbing_date = self.publish(self.main, date=timezone.now() + timedelta(days=1), max_participants=2)
        self.assertIn('joinClimbingDate', self.calendar(third))
        for _ in range(2):
            self.assertEqual(self.call('join_climbing_date', self.user, climbing_date, join=True), 200)
        self.assertEqual(self.call('join_climbing_date', third, climbing_date, join=True), 403)
        self.assertEqual(climbing_date.participants.get(), self.user)
        page = self.calendar(third)
        self.assertIn('Participants (2/2)', page)
        self.assertIn('Fully booked', page)
        self.assertNotIn('joinClimbingDate', page)
        self.assertIn('leaveClimbingDate', self.calendar(self.user))
        self.call('join_climbing_date', self.user, climbing_date, join=False)
        self.assertEqual(self.call('join_climbing_date', third, climbing_date, join=True), 200)

    def test_maximum_in_the_form(self):
        for value, is_error in ((1, True), (2, False), ('', False)):
            answer = model_socket("ClimbingDate", "create", self.user, data=self.data(max_participants=value))
            self.assertEqual(answer["is_error"], is_error, value)
        climbing_date = ClimbingDate.objects.first()
        climbing_date.participants.add(self.other, User.objects.create_user(
            email="third@example.com", password="x", account_number="third"))
        for value, is_error in ((2, True), (3, False)):
            answer = model_socket("ClimbingDate", "save", self.user, pk=climbing_date.pk,
                                  data=self.data(max_participants=value))
            self.assertEqual(answer["is_error"], is_error, value)

    def test_queries_do_not_grow_with_the_dates(self):
        def count():
            with CaptureQueriesContext(connection) as queries:
                self.calendar(self.user)
            return len(queries)

        self.publish(self.main).participants.add(self.user)
        count()
        before = count()
        for _ in range(3):
            self.publish(self.main).participants.add(self.user)
        self.assertEqual(count(), before)

    def test_edit(self):
        climbing_date = self.publish(self.main, self.user, date=timezone.now() + timedelta(days=1), description='Old')
        climbing_date.participants.add(self.other)
        self.assertIn('Edit date', self.calendar(self.user))
        self.assertNotIn('Edit date', self.calendar(self.other))
        # The date keeps its gym, although the user has left it.
        User.objects.filter(pk=self.user.pk).update(main_gym=None)
        user = User.objects.get(pk=self.user.pk)
        html = model_socket("ClimbingDate", "edit_form", user, pk=climbing_date.pk)["html"]
        self.assertInHTML(f'<option value="{self.main.pk}" selected>Main Gym</option>', html)
        self.assertIn('Old', html)
        self.assertNotIn('Foreign Gym', html)
        self.assertTrue(model_socket("ClimbingDate", "edit_form", self.other, pk=climbing_date.pk)["is_error"])
        answer = model_socket("ClimbingDate", "save", user, pk=climbing_date.pk,
                              data=self.data(description='New', publisher=self.other.pk))
        self.assertFalse(answer["is_error"], answer)
        climbing_date.refresh_from_db()
        self.assertEqual((climbing_date.description, climbing_date.publisher), ('New', self.user))
        self.assertEqual(climbing_date.participants.get(), self.other)

    def test_joining_keeps_an_edit(self):
        climbing_date = self.publish(self.main)
        edited = timezone.now() + timedelta(days=3)
        ClimbingDate.objects.filter(pk=climbing_date.pk).update(date=edited)
        climbing_date.set_participation(self.user, True)
        self.assertEqual(ClimbingDate.objects.get().date, edited)
