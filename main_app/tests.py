import math
from datetime import timedelta

from django.test import TestCase

from .management.commands.pattern_seed import fill_pattern
from .management.commands.test_seed import fill_gyms
from .models import SdcUser as User, UserSettings, ExerciseDay, ExercisePlan, FONT_GRADES_CHOICES, MAX_POINTS, \
    FONT_GRADES, WorkoutPattern
from django.utils import timezone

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
        assert len(sets[0].exerciseelement_set.all()) == 9
        assert len(sets[1].exerciseelement_set.all()) == 24
        assert len(sets[2].exerciseelement_set.all()) == 9