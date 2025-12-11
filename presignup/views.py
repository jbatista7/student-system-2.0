from django.shortcuts import render, redirect, reverse
from .models import Presignup
from .token_generator import account_activation_token
from django.utils.http import urlsafe_base64_decode

# Create your views here.


from .token_generator import account_activation_token
def pre_signup_activate_view(request,uidb64,token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        preuser = Presignup.objects.get(id=uid)
        # privatepack = PrivatePack.objects.get(name=preuser.private_pack)
    except (TypeError,ValueError,OverflowError,Presignup.DoesNotExist):
        preuser = None

    token_maker = account_activation_token
    # new_password_token = token_maker.make_token(preuser)
    if preuser is not None and token_maker.check_token(preuser,token):

        # user_profile = Student.objects.get(user_id=preuser.id)

        # user_profile.email_confirmed = True
        # user_profile.save()

        new_password_token = token_maker.make_token(preuser)

        context = {
            'pk': preuser.pk,
        }
        # return redirect('accounts:password-reset-confirm-view', uidb64, new_password_token)
        return redirect(reverse('shop:payu_presignup', kwargs=context)) #render(request,'presignup/presignup.html', context)
    else:
        return render(request,'presignup/activation_failed.html')