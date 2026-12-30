from django.conf import settings
from django.http import HttpRequest
from django.utils import translation


class SocketLocaleMiddleware:
    """
    Django's LocaleMiddleware only sees HTTP requests, but SDC renders forms and model views over WebSockets. This
    chooses the language of a socket in the same way: language switch (cookie), then the browser's languages.
    Needs scope['cookies'], so it belongs inside AuthMiddlewareStack.
    """

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        request = HttpRequest()
        request.COOKIES = scope.get('cookies', {})
        for name, value in scope.get('headers', []):
            if name == b'accept-language':
                request.META['HTTP_ACCEPT_LANGUAGE'] = value.decode('latin1')
        with translation.override(translation.get_language_from_request(request)):
            return await self.app(scope, receive, send)
