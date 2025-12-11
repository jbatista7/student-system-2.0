from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.views.generic.base import RedirectView #https://zerotobyte.com/django-redirect-explained/

from django.conf import settings
from shop.utils import unique_referencecode_id_generator, site, md5_string

from django.contrib.auth import get_user_model
User = get_user_model()

from profiles.models import Teacher, Student

def logout_view(request):
    logout(request)
    return redirect('login')

def login_view(request):
    error_message = None
    form = AuthenticationForm
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None and user.is_admin==False: 
                if user.role:
                    if user.role == 'student':
                        user_profile = Student.objects.get(user_id=user.id)
                    elif user.role == 'teacher':
                        user_profile = Teacher.objects.get(user_id=user.id)

                    if user_profile.email_confirmed == True:               
                        # last_login = user.last_login
                        login(request, user)
                        # https://stackoverflow.com/questions/38431166/redirect-to-next-after-login-in-django
                        next = request.GET.get('next')
                        if next:
                            if request.GET.get('next') == '/schedules/private-bookings/active/':
                                return redirect('schedules:private-booking-active')
                            else:
                                return redirect(request.GET.get('next'))
                        return redirect('schedules:private-booking-active')
                    else:
                        error_message = 'Oops ... something went wrong'
                else:
                    error_message = 'Oops ... something went wrong'
        else:
            if User.objects.filter(email=form.cleaned_data.get('username')).exists():
                current_user = User.objects.get(email=form.cleaned_data.get('username'))

                error_message = 'Oops ... your account is deactivated. Please contact the mokka team.'

                if current_user.is_active==False and current_user.role == 'student':
                    st = current_user.student

                    payu_config = settings.PAYU_CONFIG

                    payu_ApiKey = payu_config.get('ApiKey')
                    payu_merchantId = payu_config.get('merchantId')
                    payu_referenceCode = unique_referencecode_id_generator(st, 'DebtPayment')   

                    payu_amount = st.pending_debt
                    payu_currency = 'USD' #preuser.curr

                    payu_signature = md5_string(f"{payu_ApiKey}~{payu_merchantId}~{payu_referenceCode}~{payu_amount}~{payu_currency}")

                    url = str(site(request).get('site_root'))
                    responseUrl = url + "/payment/debt/response/"
                    confirmationUrl = url + "/payment/debt/confirmation/"

                    data = {
                        "url": payu_config.get('url'),
                        "merchantId": payu_merchantId,
                        "accountId": payu_config.get('accountId'),
                        "description": payu_config.get('description'),
                        "tax": payu_config.get('tax'),
                        "taxReturnBase": payu_config.get('taxReturnBase'),
                        "test": payu_config.get('test'),
                        "responseUrl": responseUrl,
                        "confirmationUrl": confirmationUrl,
                        "currency": payu_currency,
                        "referenceCode": payu_referenceCode,
                        "amount": payu_amount,
                        "signature": payu_signature,
                        "buyerEmail": current_user.email,
                        "buyerFullName": current_user.full_name(),
                    }

                    pending_debt = st.pending_debt
                    debt_message = st.debt_message
                    context = {
                        # 'form': form,
                        'student': st,
                        'pending_debt': pending_debt,
                        'debt_message': debt_message,
                        'data': data,
                    }
                    return render(request, 'shop/inactive_student.html', context)

            error_message = 'Oops ... something went wrong' 

    context = {
        'form': form,
        'error_message': error_message
    }

    return render(request, 'auth/login.html', context)

class HomeRedirectView(RedirectView):
  url = '/schedules/private-bookings/active/'

