from django.utils.translation import gettext_lazy as _

WORKOUT_SET_TYPE = [('warm', _('Warmup')), ('main', _('Main')), ('cool', _('Cooldown'))]

# What one exercise of a set may ask for: (minimum, maximum, amount per point ratio) for repetitions (r) and seconds (s).
# The ratio is the exercise's share of the set's points divided by Exercise.points(). Harder grades get harder exercises
# and more rounds (ExerciseSet.number_of_rounds), not more repetitions.
AMOUNT_LIMITS = {
    'warm': {'r': (10, 15, 0.22), 's': (20, 40, 0.66)},
    'main': {'r': (5, 15, 0.3), 's': (15, 45, 1)},
    'cool': {'r': (10, 15, 0.22), 's': (20, 45, 0.22)},
}
# The most repetitions or seconds of one exercise in a whole set, all rounds together.
MAX_TOTAL = {'r': 60, 's': 180}
# Warmup and cooldown do not get more rounds than this.
MAX_WARM_COOL_ROUNDS = 3
# Main sets choose from at least this many exercises (the longest pattern has 8), if there are enough.
MIN_CANDIDATES = 8

WORKOUT_TYPE = [('e', _('Endurance')), ('m', _('Maximum strength')), ('b', _('Balanced')), ('g', _('Gym')), ('g+', _('Gym+'))]
# How a finished workout felt; positive means too hard.
WORKOUT_RATING = [(-1, _('Too easy')), (0, _('Just right')), (1, _('Too hard'))]

# Ratings change the rounds of the main sets: how many equal ratings in a row, and the lowest and highest change.
RATINGS_IN_A_ROW = 2
EXTRA_ROUNDS_LIMITS = (-3, 2)

STRAIN = [('a', _('Arms')), ('l', _('Legs')), ('c', _('Core'))]

TIME_CHOICES = (
    ("no", _("No time!")),
    ("home", _("Training at home")),
    ("gym", _("Boulder or Climbing at the gym")),
    ("outdoor", _("Boulder or Climbing outdoor")),
)




FONT_GRADES = ["3", "4", "4+", "5A", "5A+", "5B", "5B+", "5C", "5C+", "6A", "6A+", "6B", "6B+", "6C", "6C+", "7A",
               "7A+", "7B", "7B+", "7C", "7C+", "8A", "8A+", "8B", "8B+", "8C", "8C+", "9A"]
FONT_GRADES_CHOICES = [
                          (-1, _("I don`t boulder")),
                      ] + [(i, v) for i, v in enumerate(FONT_GRADES)]

UIAA_GRADES = ["I", "II", "III", "IV-", "IV", "IV+", "V-", "V", "V+", "VI-", "VI", "VI+", "VII-", "VII", "VII+",
               "VIII-", "VIII", "VIII+", "IX-", "IX", "IX+", "X-", "X", "X+", "XI-", "XI", "XI+", "XII-", "XII", "XII+"]

UIAA_GRADES_CHOICES = [
                          (-1, _("I don`t climb")),
                      ] + [(i, v) for i, v in enumerate(UIAA_GRADES)]