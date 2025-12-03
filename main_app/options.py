from django.utils.translation import gettext_lazy as _

WORKOUT_SET_TYPE = [('warm', _('Warmup')), ('cool', _('Cooldown')), ('main', _('Main'))]
WORKOUT_TYPE = [('e', 'Endurance'), ('m', 'Maximum strength'), ('g', 'Gym'), ('g+', 'Gym+')]
STRAIN = [('a', 'Arms'), ('l', 'Legs'), ('c', 'Core')]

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