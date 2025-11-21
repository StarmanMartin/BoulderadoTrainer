from django.template.loader import render_to_string

from datetime import datetime, UTC
import jwt
from django.core.mail import EmailMessage
from django.conf import settings
from django.utils.translation import gettext_lazy as _


def send_confirm_email(user):
    email_template_name = 'sdc_user/email/confirm.html'
    encoded_jwt = jwt.encode({
        "user": user.id,
        "iat": int(datetime.now(UTC).timestamp())    # issued at
    }, settings.JWT['secret'], algorithm=settings.JWT['algorithm'])

    context = {'jwt': encoded_jwt, 'user': user, 'url': f'${settings.HOME_URL}/~sdc-confirm-email~&1.token={encoded_jwt}'}

    html_content = render_to_string(email_template_name, context=context)

    msg = EmailMessage(_('Confirmation'), html_content, from_email=settings.DEFAULT_FROM_EMAIL, to=[user.email])
    msg.content_subtype = "html"  # Main content is now text/html
    msg.send(fail_silently=False)
