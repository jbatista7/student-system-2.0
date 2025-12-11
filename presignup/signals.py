from .models import Presignup
from django.contrib.auth import get_user_model
from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
# from .token_generator import activation_key_generator
from .token_generator import account_activation_token

User = get_user_model()

@receiver(post_save, sender=Presignup)
def post_save_create_presignup(sender, instance, created, **kwargs):
    if created:

        # Email Address Confirmation Email
        site = settings.DEFAULT_DOMAIN
        protocol = site.split('://')[0]
        current_site = site.split('://')[1]#get_current_site(request)
        email_subject = "Hey! Create your Mokka World Account"
        body = render_to_string('presignup/presignup_email_confirmation.html',{
            'protocol': protocol,
            'domain': current_site,#current_site.domain,
            'uid': urlsafe_base64_encode(force_bytes(instance.pk)),
            'token': account_activation_token.make_token(instance)  # https://devpress.csdn.net/python/630458c7c67703293080b95f.html
        })
       

        email = EmailMessage(
            email_subject,
            body,
            settings.EMAIL_HOST_USER,
            # settings.DEFAULT_FROM_EMAIL,
            [instance.email],
            )
        # email.fail_silently = False #True
        email.send()