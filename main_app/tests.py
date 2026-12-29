import json
import math
from datetime import date, timedelta

from asgiref.sync import async_to_sync
from channels.testing import WebsocketCommunicator
from django.contrib.auth.hashers import make_password
from django.core import mail
from django.template.loader import render_to_string
from django.test import TestCase, TransactionTestCase

from .forms import SdcUserChangeForm, SdcUserCreationForm
from .management.commands.pattern_seed import fill_pattern
from .management.commands.test_seed import fill_gyms
from .models import SdcUser as User, Gym, UserSettings, ExerciseDay, ExercisePlan, FONT_GRADES_CHOICES, MAX_POINTS, \
    FONT_GRADES, WorkoutPattern, Exercise
from django.utils import timezone

from .options import UIAA_GRADES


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

        today = timezone.now()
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
        """Test the points calculation."""
        self.settings.bouldering_grade = FONT_GRADES_CHOICES[1][0]
        self.settings.climbing_grade = FONT_GRADES_CHOICES[1][0]
        self.settings.calculate_points()
        self.assertEqual(self.settings.workout_points, MAX_POINTS / 10)
        for (idx,name) in FONT_GRADES_CHOICES[1:]:
            self.settings.bouldering_grade = idx
            self.settings.calculate_points()
            expected_points = (MAX_POINTS * math.ceil(10 * (idx + 1) / len(FONT_GRADES))) // 10
            # print(f"{name}: {self.settings.workout_points}")
            self.assertEqual(self.settings.workout_points, expected_points)
        self.assertEqual(self.settings.workout_points, MAX_POINTS)
        self.settings.save()

    def test_week(self):
        """Test the points calculation."""
        self.settings.organize_week()
        self.settings.save()
        self.assertEqual(self.settings.workout_plan, '0.8:m,e,+,a,-,_,_')

    def test_plan_day(self):
        """Test the points calculation."""
        for w in WorkoutPattern.objects.all():
            if w.id not in [3, 5]:
                w.delete()

        # Points of one exerciser in a set decided by max Points of one exercise should not be more the 15 repetitions
        a = WorkoutPattern.objects.all()[0].get_normalized_pattern(MAX_POINTS)[0 - 1] / 1000
        self.assertGreater(a, 12)
        self.assertLessEqual(a, 15)
        # Same for minimal points
        b = WorkoutPattern.objects.all()[0].get_normalized_pattern(MAX_POINTS/10)[0 - 1] / 100
        self.assertGreater(b, 12)
        self.assertLessEqual(b, 15)


        self.settings.organize_week()
        self.settings.save()
        self.assertEqual(self.settings.workout_plan, '0.8:m,e,+,a,-,_,_')

        ed: ExerciseDay = self.settings.plan_day(0)
        plans = ed.day_plan.all()
        self.assertEqual(len(plans), 1)
        sets = plans[0].exerciseset_set.all()
        self.assertEqual(len(sets), 3)
        assert len(sets[0].exercises.all()) == 9
        assert len(sets[1].exercises.all()) == 24
        assert len(sets[2].exercises.all()) == 9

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
                if grade == 'I' and e.name_de == 'Liegestütze auf den Knien':
                    assert amount_min == 7
                    assert amount_max == 21

                if grade == 'I' and e.name_de == 'Hohes Knieheben':
                    assert amount_min == 7
                    assert amount_max == 21

                if grade == 'II' and e.name_de == 'Liegestütze auf den Knien':
                    assert amount_min == 14
                    assert amount_max == 42

                if grade == 'II' and e.name_de == 'Hohes Knieheben':
                    assert amount_min == 14
                    assert amount_max == 42

                if grade == 'III' and e.name_de == 'Liegestütze auf den Knien':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'III' and e.name_de == 'Hohes Knieheben':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'III' and e.name_de == 'Beckenheben':
                    assert amount_min == 11
                    assert amount_max == 32

                if grade == 'IV-' and e.name_de == 'Liegestütze auf den Knien':
                    assert amount_min == 28
                    assert amount_max == 84

                if grade == 'IV-' and e.name_de == 'Hohes Knieheben':
                    assert amount_min == 28
                    assert amount_max == 84

                if grade == 'IV-' and e.name_de == 'Beckenheben':
                    assert amount_min == 14
                    assert amount_max == 42

                if grade == 'IV' and e.name_de == 'Liegestütze auf den Knien':
                    assert amount_min == 35
                    assert amount_max == 105

                if grade == 'IV' and e.name_de == 'Hohes Knieheben':
                    assert amount_min == 35
                    assert amount_max == 105

                if grade == 'IV' and e.name_de == 'Beckenheben':
                    assert amount_min == 18
                    assert amount_max == 53

                if grade == 'IV+' and e.name_de == 'Hampelmänner':
                    assert amount_min == 14
                    assert amount_max == 42

                if grade == 'IV+' and e.name_de == 'Beckenheben':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'IV+' and e.name_de == 'Kniebeuge am Stuhl':
                    assert amount_min == 14
                    assert amount_max == 42

                if grade == 'V-' and e.name_de == 'Hampelmänner':
                    assert amount_min == 17
                    assert amount_max == 49

                if grade == 'V-' and e.name_de == 'Beckenheben':
                    assert amount_min == 25
                    assert amount_max == 73

                if grade == 'V-' and e.name_de == 'Kniebeuge am Stuhl':
                    assert amount_min == 17
                    assert amount_max == 49

                if grade == 'V' and e.name_de == 'Hampelmänner':
                    assert amount_min == 19
                    assert amount_max == 56

                if grade == 'V' and e.name_de == 'Beckenheben':
                    assert amount_min == 28
                    assert amount_max == 84

                if grade == 'V' and e.name_de == 'Kniebeuge am Stuhl':
                    assert amount_min == 19
                    assert amount_max == 56

                if grade == 'V+' and e.name_de == 'Kniebeugen':
                    assert amount_min == 16
                    assert amount_max == 47

                if grade == 'V+' and e.name_de == 'Hampelmänner':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'V+' and e.name_de == 'Superman':
                    assert amount_min == 16
                    assert amount_max == 47

                if grade == 'V+' and e.name_de == 'Kniebeuge am Stuhl':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'VI-' and e.name_de == 'Kniebeugen':
                    assert amount_min == 18
                    assert amount_max == 53

                if grade == 'VI-' and e.name_de == 'Hampelmänner':
                    assert amount_min == 24
                    assert amount_max == 70

                if grade == 'VI-' and e.name_de == 'Superman':
                    assert amount_min == 18
                    assert amount_max == 53

                if grade == 'VI-' and e.name_de == 'Kniebeuge am Stuhl':
                    assert amount_min == 24
                    assert amount_max == 70

                if grade == 'VI' and e.name_de == 'Kniebeugen':
                    assert amount_min == 20
                    assert amount_max == 58

                if grade == 'VI' and e.name_de == 'Hampelmänner':
                    assert amount_min == 26
                    assert amount_max == 77

                if grade == 'VI' and e.name_de == 'Superman':
                    assert amount_min == 20
                    assert amount_max == 58

                if grade == 'VI' and e.name_de == 'Kniebeuge am Stuhl':
                    assert amount_min == 26
                    assert amount_max == 77

                if grade == 'VI+' and e.name_de == 'Kniebeugen':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'VI+' and e.name_de == 'Tiefe Kniebeuge':
                    assert amount_min == 17
                    assert amount_max == 50

                if grade == 'VI+' and e.name_de == 'Superman':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'VII-' and e.name_de == 'Kniebeugen':
                    assert amount_min == 23
                    assert amount_max == 68

                if grade == 'VII-' and e.name_de == 'Tiefe Kniebeuge':
                    assert amount_min == 19
                    assert amount_max == 55

                if grade == 'VII-' and e.name_de == 'Superman':
                    assert amount_min == 23
                    assert amount_max == 68

                if grade == 'VII' and e.name_de == 'Kniebeugen':
                    assert amount_min == 25
                    assert amount_max == 73

                if grade == 'VII' and e.name_de == 'Tiefe Kniebeuge':
                    assert amount_min == 20
                    assert amount_max == 59

                if grade == 'VII' and e.name_de == 'Superman':
                    assert amount_min == 25
                    assert amount_max == 73

                if grade == 'VII+' and e.name_de == 'Ausfallschritte':
                    assert amount_min == 18
                    assert amount_max == 53

                if grade == 'VII+' and e.name_de == 'Liegestütz':
                    assert amount_min == 18
                    assert amount_max == 53

                if grade == 'VII+' and e.name_de == 'Tiefe Kniebeuge':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'VIII-' and e.name_de == 'Ausfallschritte':
                    assert amount_min == 19
                    assert amount_max == 56

                if grade == 'VIII-' and e.name_de == 'Liegestütz':
                    assert amount_min == 19
                    assert amount_max == 56

                if grade == 'VIII-' and e.name_de == 'Tiefe Kniebeuge':
                    assert amount_min == 23
                    assert amount_max == 67

                if grade == 'VIII' and e.name_de == 'Ausfallschritte':
                    assert amount_min == 20
                    assert amount_max == 60

                if grade == 'VIII' and e.name_de == 'Liegestütz':
                    assert amount_min == 20
                    assert amount_max == 60

                if grade == 'VIII' and e.name_de == 'Tiefe Kniebeuge':
                    assert amount_min == 24
                    assert amount_max == 71

                if grade == 'VIII+' and e.name_de == 'Sit-ups':
                    assert amount_min == 18
                    assert amount_max == 54

                if grade == 'VIII+' and e.name_de == 'Ausfallschritte':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'VIII+' and e.name_de == 'Crunches':
                    assert amount_min == 18
                    assert amount_max == 54

                if grade == 'VIII+' and e.name_de == 'Klimmzug (Stange)':
                    assert amount_min == 18
                    assert amount_max == 54

                if grade == 'VIII+' and e.name_de == 'Liegestütz':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'IX-' and e.name_de == 'Sit-ups':
                    assert amount_min == 19
                    assert amount_max == 57

                if grade == 'IX-' and e.name_de == 'Ausfallschritte':
                    assert amount_min == 22
                    assert amount_max == 66

                if grade == 'IX-' and e.name_de == 'Crunches':
                    assert amount_min == 19
                    assert amount_max == 57

                if grade == 'IX-' and e.name_de == 'Klimmzug (Stange)':
                    assert amount_min == 19
                    assert amount_max == 57

                if grade == 'IX-' and e.name_de == 'Liegestütz':
                    assert amount_min == 22
                    assert amount_max == 66

                if grade == 'IX' and e.name_de == 'Sit-ups':
                    assert amount_min == 20
                    assert amount_max == 60

                if grade == 'IX' and e.name_de == 'Ausfallschritte':
                    assert amount_min == 24
                    assert amount_max == 70

                if grade == 'IX' and e.name_de == 'Crunches':
                    assert amount_min == 20
                    assert amount_max == 60

                if grade == 'IX' and e.name_de == 'Klimmzug (Stange)':
                    assert amount_min == 20
                    assert amount_max == 60

                if grade == 'IX' and e.name_de == 'Liegestütz':
                    assert amount_min == 24
                    assert amount_max == 70

                if grade == 'IX+' and e.name_de == 'Sit-ups':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'IX+' and e.name_de == 'Crunches':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'IX+' and e.name_de == 'Klimmzug (Stange)':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'IX+' and e.name_de == 'Plank':
                    assert amount_min == 19
                    assert amount_max == 55

                if grade == 'IX+' and e.name_de == 'Bank-Dips':
                    assert amount_min == 19
                    assert amount_max == 55

                if grade == 'IX+' and e.name_de == 'Split Squat':
                    assert amount_min == 19
                    assert amount_max == 55

                if grade == 'X-' and e.name_de == 'Sit-ups':
                    assert amount_min == 22
                    assert amount_max == 66

                if grade == 'X-' and e.name_de == 'Crunches':
                    assert amount_min == 22
                    assert amount_max == 66

                if grade == 'X-' and e.name_de == 'Klimmzug (Stange)':
                    assert amount_min == 22
                    assert amount_max == 66

                if grade == 'X-' and e.name_de == 'Plank':
                    assert amount_min == 20
                    assert amount_max == 58

                if grade == 'X-' and e.name_de == 'Bank-Dips':
                    assert amount_min == 20
                    assert amount_max == 58

                if grade == 'X-' and e.name_de == 'Split Squat':
                    assert amount_min == 20
                    assert amount_max == 58

                if grade == 'X' and e.name_de == 'Sit-ups':
                    assert amount_min == 23
                    assert amount_max == 69

                if grade == 'X' and e.name_de == 'Crunches':
                    assert amount_min == 23
                    assert amount_max == 69

                if grade == 'X' and e.name_de == 'Klimmzug (Stange)':
                    assert amount_min == 23
                    assert amount_max == 69

                if grade == 'X' and e.name_de == 'Plank':
                    assert amount_min == 20
                    assert amount_max == 60

                if grade == 'X' and e.name_de == 'Bank-Dips':
                    assert amount_min == 20
                    assert amount_max == 60

                if grade == 'X' and e.name_de == 'Split Squat':
                    assert amount_min == 20
                    assert amount_max == 60

                if grade == 'X+' and e.name_de == 'Plank':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'X+' and e.name_de == 'Bank-Dips':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'X+' and e.name_de == 'Split Squat':
                    assert amount_min == 21
                    assert amount_max == 63

                if grade == 'XI-' and e.name_de == 'Plank':
                    assert amount_min == 22
                    assert amount_max == 66

                if grade == 'XI-' and e.name_de == 'Bank-Dips':
                    assert amount_min == 22
                    assert amount_max == 66

                if grade == 'XI-' and e.name_de == 'Split Squat':
                    assert amount_min == 22
                    assert amount_max == 66

                if grade == 'XI' and e.name_de == 'Plank':
                    assert amount_min == 23
                    assert amount_max == 68

                if grade == 'XI' and e.name_de == 'Bank-Dips':
                    assert amount_min == 23
                    assert amount_max == 68

                if grade == 'XI' and e.name_de == 'Split Squat':
                    assert amount_min == 23
                    assert amount_max == 68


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
