# https://stackoverflow.com/questions/1633109/creating-a-mime-email-template-with-images-to-send-with-python-django
# https://mailtrap.io/blog/python-send-email/
#https://djangosnippets.org/snippets/3001/




# 
# https://www.code-learner.com/python-send-html-image-and-attachment-email-example/
# https://velog.io/@sjp5554/Sending-HTML-emails-with-embedded-images-from-Django
# https://markvanlent.dev/2014/01/15/sending-emails-with-embedded-images-in-django/
# https://learnbatta.com/blog/sending-images-in-django-email/
# https://github.com/aiworkplace/SendEmail
# 
# https://codepen.io/rKalways/pen/RwwQGKd
# https://codepen.io/fullsphere-adam/pen/eYKVOyz
# https://codepen.io/pandapen/pen/LYBmaJK
# https://codepen.io/shift-tech/pen/eMdePP
# 
# https://zetcode.com/python/smtplib/
# https://gist.github.com/turicas/1455741/6af35a2210af581767819e7c21df8868d4975c9f
# https://realpython.com/python-send-email/
# https://thepythonguru.com/sending-emails-in-python-tutorial-with-code-examples/
# https://www.codesnail.com/how-to-send-emails-with-python/
# https://nemecek.be/blog/8/django-how-to-send-image-file-as-part-of-response
# https://djangocentral.com/sending-emails-with-csv-attachment-using-python/
# https://copyprogramming.com/howto/sending-a-html-email-in-django-duplicate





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


        # email = EmailMessage(
        #     email_subject,
        #     body,
        #     settings.EMAIL_HOST_USER,
        #     # settings.DEFAULT_FROM_EMAIL,
        #     [instance.email],
        #     )
        # # email.fail_silently = False #True
        # email.send()

        # import the necessary components first

        from email.mime.text import MIMEText
        from email.mime.multipart import MIMEMultipart
        import base64
        from pathlib import Path
        from django.core.mail import send_mail


        sender_email = settings.EMAIL_HOST_USER
        receiver_email = instance.email
        message = MIMEMultipart("alternative")
        message["Subject"] = "inline embedding"
        message["From"] = sender_email
        message["To"] = receiver_email

        BASE_DIR = Path(__file__).resolve().parent.parent
        path = BASE_DIR / "2n3055_xTFkrRe.jpg"
        image = base64.b64encode(path.open(mode='rb').read()).decode()

        html = render_to_string('presignup/presignup_email_confirmation.html',{
            'image': image,
            'protocol': protocol,
            'domain': current_site,#current_site.domain,
            'uid': urlsafe_base64_encode(force_bytes(instance.pk)),
            'token': account_activation_token.make_token(instance)  # https://devpress.csdn.net/python/630458c7c67703293080b95f.html
        })

        part = MIMEText(html, "html")
        message.attach(part)
        # email = EmailMessage(
        #     email_subject,
        #     message.as_string(),
        #     settings.EMAIL_HOST_USER,
        #     # settings.DEFAULT_FROM_EMAIL,
        #     [instance.email],
        #     )
        # email.fail_silently = False #True
        # email.send()
        msg = EmailMessage(email_subject, None, settings.EMAIL_HOST_USER, [instance.email])
        msg.attach(message) # Attach the raw MIMEBase descendant. This is a public method on EmailMessage
        msg.send()

