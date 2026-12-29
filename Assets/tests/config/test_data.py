"""
Data for the jest tests. Assets/tests/config/pre-test-setup.js runs this script on the empty jest database
(DB_PYTHON_SCRIPT in Assets/.sdc_env). Use made-up data only: never copy a real database here.
"""
from main_app.models import Gym, SdcUser

gym = Gym.objects.create(pk=1, name='Test Gym', url='https://example.com', street='Test street 1', city='Test city',
                         postal_code='12345', country='Germany')
SdcUser.objects.create_user(email='climber@example.com', password='climb-Hard-42', account_number='1001',
                            main_gym=gym, is_confirmed=True)
