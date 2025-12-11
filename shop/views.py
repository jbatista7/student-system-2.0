from ast import For
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from payment.models import CreditPayment, PresignupPayment
from schedules.models import GroupBooking, PrivatePackPurchased
from presignup.models import Presignup
from lessons.models import PrivatePack
from profiles.models import Student
from .models import CreditPrice, CreditPromotion

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.contrib.auth import get_user_model
from schedules.decorators import allowed_users, privacy_policies_required
from django.conf import settings
from .utils import unique_referencecode_id_generator, site, md5_string
# from payment.utils import CURRENCY_CHOICES

# Create your views here.

User = get_user_model()

@login_required
@privacy_policies_required()
def grouppack_view(request):
    user_id = request.user.id
    groupbooking_qs = GroupBooking.objects.exclude(students__user_id=user_id)
    context = {
        'groupbooking': groupbooking_qs
    }
    return render(request, 'shop/group-pack.html', context)


@login_required
@allowed_users(allowed_roles=['student'])
@privacy_policies_required()
def privatepack_view(request):
    # user_id = request.user.id
    user = request.user
    student = Student.objects.get(user=user)
    # exclude private purchased pack already
    # https://www.codespeedy.com/exclude-one-or-multiple-objects-from-django-queryset/
    privatepack_exclude_qs = PrivatePackPurchased.objects.filter(student=student)
    private_pack_exclude_id = [privatepurchasedpack.pack.id for privatepurchasedpack in privatepack_exclude_qs]
    privatepack_qs = PrivatePack.objects.filter(level=student.level).exclude(id__in=private_pack_exclude_id) 
    context = {
        'privatepack': privatepack_qs
    }
    return render(request, 'shop/private-pack.html', context)


@login_required
@allowed_users(allowed_roles=['student'])
@privacy_policies_required()
def get_grouplesson(request, pk):
    obj = GroupBooking.objects.get(pk=pk)
    if request.is_ajax():
        user_id = request.user.id
        user_profile = Student.objects.get(user_id=user_id)
        user_balance = user_profile.balance
        grouppack_credit = obj.pack_credits
        if grouppack_credit <= user_balance:
            # add_student(pk, user_profile)
            if obj.group_pack.number_of_students > obj.students.count():
                try:
                    obj.students.add(user_profile)
                    credit = user_balance - grouppack_credit
                    user_profile.balance=credit
                    user_profile.save()
                    if obj.students.count() == obj.group_pack.number_of_students:
                        obj.status='ongoing'
                        obj.save()
                    return JsonResponse({})
                except:
                    return JsonResponse({'msg':'Unknown.'})
            return JsonResponse({'msg':'It is currently unavailable, please try again later.'})
        return JsonResponse({'msg':'Your credits are not enough. Get more credits.'})


@login_required
@allowed_users(allowed_roles=['student'])
@privacy_policies_required()
def get_privatelesson(request, pk):
    obj = PrivatePack.objects.get(pk=pk)
    if request.is_ajax():
        user_id = request.user.id
        user_profile = Student.objects.get(user_id=user_id)
        user_balance = user_profile.balance
        privatepack_credit = obj.pack_credits
        if privatepack_credit <= user_balance:
            try:
                PrivatePackPurchased.objects.create(student=user_profile, pack=obj, pack_credits=privatepack_credit)
                credit = user_balance - privatepack_credit
                user_profile.balance=credit
                user_profile.save()
                return JsonResponse({})
            except:
                return JsonResponse({'msg':'Unknown.'})
        return JsonResponse({'msg':'Your credits are not enough. Get more credits.'})


def payu_presignup(request, *args, **kwargs):
    preuser = Presignup.objects.get(id=kwargs['pk'])
    payu_config = settings.PAYU_CONFIG

    payu_ApiKey = payu_config.get('ApiKey')
    payu_merchantId = payu_config.get('merchantId')
    payu_referenceCode = unique_referencecode_id_generator(preuser.email, 'PresignupPayment')    
    # import random
    # payu_referenceCode = "PaymentUser" + str(random.randrange(10, 10000)) # modified
    # payu_referenceCode = "Payment" + 
    credit = CreditPrice.objects.get()
    payu_amount = preuser.credit_quantity * credit.price
    payu_currency = payu_config.get('currency') #preuser.curr

    # payu_signature = md5_string(f"{payu_ApiKey}~{payu_merchantId}~{payu_referenceCode}~{payu_amount}~{payu_currency}")
    payu_signature = md5_string(f"{payu_ApiKey}~{payu_merchantId}~{payu_referenceCode}~{payu_amount}~{payu_currency}")
    # "ApiKey~merchantId~referenceCode~amount~currency"
    # "ApiKey~merchantId~referenceCode~amount~currency~paymentMethods~iin~pseBanks"
    # "4Vj8eK4rloUd272L48hsrarnUA~508029~Payment001~130.5~USD"


    url = str(site(request).get('site_root'))
    responseUrl = url + "/payment/presignup/response/"
    confirmationUrl = url + "/payment/presignup/confirmation/"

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
        "buyerEmail": preuser.email,
        "buyerFullName": preuser.full_name(),
    }

    context = {
        'credit_quantity': preuser.credit_quantity,
        # 'currencies': CURRENCY_CHOICES,
        'credit': credit,
        'data': data
    }

    return render(request, 'shop/payu_presignup.html', context)

def pay_debt(request, *args, **kwargs):
    st = Student.objects.get(id=kwargs['pk'])
    payu_config = settings.PAYU_CONFIG

    payu_ApiKey = payu_config.get('ApiKey')
    payu_merchantId = payu_config.get('merchantId')
    payu_referenceCode = unique_referencecode_id_generator(st.id, 'DebtPayment')   

    payu_amount = st.pending_debt
    payu_currency = payu_config.get('currency') #preuser.curr

    # payu_signature = md5_string(f"{payu_ApiKey}~{payu_merchantId}~{payu_referenceCode}~{payu_amount}~{payu_currency}")
    payu_signature = md5_string(f"{payu_ApiKey}~{payu_merchantId}~{payu_referenceCode}~{payu_amount}~{payu_currency}")
    # "ApiKey~merchantId~referenceCode~amount~currency"
    # "ApiKey~merchantId~referenceCode~amount~currency~paymentMethods~iin~pseBanks"
    # "4Vj8eK4rloUd272L48hsrarnUA~508029~Payment001~130.5~USD"


    url = str(site(request).get('site_root'))
    responseUrl = url + "/payment/presignup/response/"
    confirmationUrl = url + "/payment/presignup/confirmation/"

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
        "buyerEmail": st.user.email,
        "buyerFullName": st.user.full_name(),
    }

    context = {
        'pending_debt': st.pending_debt,
        'data': data
    }

    return render(request, 'shop/payu_inactive_student.html', context)




@login_required
@allowed_users(allowed_roles=['student'])
@privacy_policies_required()
def payu_credit(request, **kwargs):
    credit = CreditPrice.objects.get()
    st = Student.objects.get(id=request.user.student.id)
    payu_config = settings.PAYU_CONFIG

    payu_merchantId = payu_config.get('merchantId')
    payu_referenceCode = unique_referencecode_id_generator(st.id, 'CreditPayment')    

    url = str(site(request).get('site_root'))
    responseUrl = url + "/payment/student/response/"
    confirmationUrl = url + "/payment/student/confirmation/"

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
        "currency": payu_config.get('currency'),
        "referenceCode": payu_referenceCode,
        "buyerEmail": st.user.email,
        "buyerFullName": st.user.full_name(),
    }

    txstate = ''
    if kwargs:
        txstate = kwargs['txstate']

    context = {
        'data': data,
        'credit': credit,
        # 'currencies': CURRENCY_CHOICES,
        'balance': st.balance,
        'txstate': txstate,
        'currency': payu_config.get('currency'),
    }

    return render(request, 'shop/payu_credit.html', context)


@login_required
@allowed_users(allowed_roles=['student'])
@privacy_policies_required()
def shopping(request):
    # https://fedingo.com/how-to-download-file-in-django/
    # https://stackoverflow.com/questions/36392510/django-download-a-file
    # https://www.delftstack.com/howto/django/django-download-file/
    # https://djangoadventures.com/how-to-create-file-download-links-in-django/
    # https://plainenglish.io/blog/generate-and-serve-pdf-files-with-django-e3efd9fde7bc
    # https://studygyaan.com/django/how-to-upload-and-download-files-in-django
    credit = CreditPrice.objects.get()
    st = Student.objects.get(id=request.user.student.id)
    outlets_credits = None
    outlets_privatepack = None
    outlets_grouppack = None

    outlets_credits = CreditPayment.objects.filter(student__id=st.id)
    outlets_privatepack = PrivatePackPurchased.objects.filter(student__id=st.id)
    outlets_presignup = ''
    try:
        outlets_presignup = PresignupPayment.objects.get(student__id=st.id)
    except:
        pass
    outlets_grouppack = GroupBooking.objects.filter(students__id=st.id)

    context = {
        'credit': credit,
        'outlets_credits': outlets_credits,
        'outlets_privatepack': outlets_privatepack,
        'outlets_presignup': outlets_presignup,
        'outlets_grouppack': outlets_grouppack,
        'balance': st.balance,
    }

    return render(request, 'shop/shopping.html', context)


@login_required
@allowed_users(allowed_roles=['student']) 
@privacy_policies_required()
def get_signature(request):
    if request.is_ajax:
        payu_merchantId = request.POST.get('payu_merchantId')
        payu_referenceCode = request.POST.get('payu_referenceCode')
        payu_amount = request.POST.get('payu_amount')
        payu_config = settings.PAYU_CONFIG
        payu_currency = payu_config.get('currency') #request.POST.get('payu_currency')

        payu_ApiKey = payu_config.get('ApiKey')
        payu_signature = md5_string(f"{payu_ApiKey}~{payu_merchantId}~{payu_referenceCode}~{payu_amount}~{payu_currency}")

    return JsonResponse({'sign':payu_signature})


@login_required
@allowed_users(allowed_roles=['student']) 
def payu_failure(request, **kwargs):
    return render(request, 'shop/payment/failure.html')


@login_required
@allowed_users(allowed_roles=['student'])
@privacy_policies_required() 
def payu_completed(request, **kwargs):
    return render(request, 'shop/payment/completed.html')




@login_required
@allowed_users(allowed_roles=['student'])
@privacy_policies_required()
def credit_promotion(request):
    credit = CreditPrice.objects.get()
    st = Student.objects.get(id=request.user.student.id)
    payu_config = settings.PAYU_CONFIG

    payu_merchantId = payu_config.get('merchantId')
    payu_referenceCode = unique_referencecode_id_generator(st.id, 'PromotionPayment')

    url = str(site(request).get('site_root'))
    responseUrl = url + "/payment/promotion/response/"
    confirmationUrl = url + "/payment/promotion/confirmation/"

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
        "currency": payu_config.get('currency'),
        "referenceCode": payu_referenceCode,
        "buyerEmail": st.user.email,
        "buyerFullName": st.user.full_name(),
    }

    if credit.active_promotion:
        promotion_qs = CreditPromotion.objects.all()

        context = {
            'data': data,
            'promotion_qs': promotion_qs,
            'credit': credit,
            'currency': payu_config.get('currency'),
        }
    else:
        context = {}


    return render(request, 'shop/credit_promotion.html', context)