from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from main_app.models import Gym  # your models here

User = get_user_model()


def fill_gyms(com=None):
    # Example: create default superuser if not exists
    if not User.objects.filter(email="admin@example.com").exists():
        User.objects.create_superuser(email="admin@example.com", password="1234qweR!")
        if com:
            com.stdout.write(com.style.SUCCESS("✅ Created default admin user"))
    else:
        if com:
            com.stdout.write("ℹ️ Admin user already exists")

    gym_names = ["Gravity House", "Summit Lab", "Crux Collective", "BoulderWorks", "Peak District", "Hangtime Climbing",
                 "Gripstone Gym", "The Overhang", "Basecamp Boulder", "Rocksteady Climbing", "The Ascent", "The Bloc",
                 "BoulderHub", "Project Beta", "The Crux Room", "Chalkline", "HighPoint Climbing", "Stone & Chalk",
                 "Vertical Republic", "Elevate Climbing Center", "The Sendery", "Chalk District", "Crag Central",
                 "The Edge", "Altitude Athletics", "BlocHaus", "The Gravity Den", "Stone Summit", "The Hold Room",
                 "Vertical Dreams", "Ascend Collective", "Chalk Factory", "Beta Bloc", "Peak Playhouse", "Boulder Base",
                 "The Rock Room", "Grip Gym", "Summit Society", "The Wall Project", "Apex Boulder", "Elev8 Climbing",
                 "The Griphouse", "BoulderSphere", "Project Send", "Stone Loft", "Crux Point", "The Gravity Garage",
                 "SummitSide", "BoulderBar", "Chalk & Stone", "The Ascent Room", "Grip Culture", "Rise & Climb",
                 "The Mountain Yard", "Basepoint Boulder", "Beta Works", "The Boulder Den", "Summit Bloc",
                 "Chalkline Gym", "Craghouse", "Gravity Bloc", "Boulder & Co.", "The Send Room", "Grip District",
                 "CruxLab", "Chalked Up", "The Wall House", "Ascend Studio", "Peak Collective", "Rock Loft",
                 "The Summit Room", "Hold Works", "Project Boulder", "Vertical Ground", "Rise Gym", "Gripline",
                 "Climb Haus", "The Gravity Loft", "BaseBloc", "Chalk House", "Urban Ascent", "BoulderLine",
                 "Gripstone Works", "Peak Loft", "The Crux Yard", "Alt Bloc", "Ascent Lounge", "The Climbing Room",
                 "Gravity Park", "Rock District", "Chalk Republic", "Boulder Studio", "Stone Haus", "BlocSide",
                 "The Grip Factory", "Vertical Lab", "Chalk Yard", "Boulder District", "The Send Haus",
                 "Crux Collective"]
    cities = [
        ("Berlin", "10115"),
        ("Hamburg", "20095"),
        ("Munich", "80331"),
        ("Cologne", "50667"),
        ("Frankfurt am Main", "60311"),
        ("Stuttgart", "70173"),
        ("Düsseldorf", "40213"),
        ("Dortmund", "44135"),
        ("Essen", "45127"),
        ("Bremen", "28195"),
        ("Leipzig", "04109"),
        ("Dresden", "01067"),
        ("Hanover", "30159"),
        ("Nuremberg", "90402"),
        ("Duisburg", "47051"),
        ("Bochum", "44787"),
        ("Wuppertal", "42103"),
        ("Bielefeld", "33602"),
        ("Bonn", "53111"),
        ("Münster", "48143"),
        ("Karlsruhe", "76133"),
        ("Mannheim", "68159"),
        ("Augsburg", "86150"),
        ("Wiesbaden", "65183"),
        ("Freiburg im Breisgau", "79098"),
    ]

    streets = ['Musterstraße', 'Spaßstrasse', 'Bahnhofstraße']
    for i, name in enumerate(gym_names):
        Gym.objects.get_or_create(name=name,
                                  url="http://localhost:8855",
                                  street=streets[i % len(streets)],
                                  city=cities[i % len(cities)][0],
                                  postal_code=cities[i % len(cities)][1],
                                  country="Deutschland")
    if com:
        com.stdout.write(com.style.SUCCESS("✅ Seeded categories"))  ##


class Command(BaseCommand):
    help = "Seeds the database with initial data"

    def handle(self, *args, **options):
        fill_gyms(self)
