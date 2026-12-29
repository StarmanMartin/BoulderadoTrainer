"""
Who may do what with the models over the SDC model sockets.

SDC asks every model twice: ``is_authorised(user, action, obj)`` allows or refuses the action, and
``get_queryset(user, action, obj)`` limits the rows it reaches. Everything not listed here is for superusers only.
"""

READ_ACTIONS = ('connect', 'load', 'list_view', 'detail_view', 'named_view')
EDIT_ACTIONS = ('edit_form', 'save')


class SuperuserOnly:
    """Only superusers have access."""

    @classmethod
    def is_authorised(cls, user, action, obj):
        return user.is_superuser

    @classmethod
    def get_queryset(cls, user, action, obj):
        return cls.objects.all() if user.is_superuser else cls.objects.none()


class PublicReadOnly:
    """Everyone may read (the registration needs the gyms before the login), only superusers may change."""

    @classmethod
    def is_authorised(cls, user, action, obj):
        return user.is_superuser or action in READ_ACTIONS

    @classmethod
    def get_queryset(cls, user, action, obj):
        return cls.objects.all()


class OwnerOnly:
    """Logged-in users reach their own rows only. ``owner_lookup`` is the path to the user."""
    owner_lookup = 'user'
    owner_actions = READ_ACTIONS

    @classmethod
    def is_authorised(cls, user, action, obj):
        # 'disconnect' is not checked by SDC; a socket of an anonymous visitor is refused at 'connect'.
        return user.is_superuser or (user.is_authenticated and action in cls.owner_actions)

    @classmethod
    def get_queryset(cls, user, action, obj):
        if user.is_superuser:
            return cls.objects.all()
        if not user.is_authenticated:
            return cls.objects.none()
        return cls.objects.filter(**{cls.owner_lookup: user})
