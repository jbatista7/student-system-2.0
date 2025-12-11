from hashlib import sha256
from django.shortcuts import render, redirect, reverse
from django.contrib.auth.decorators import login_required
from presignup.models import Presignup
from profiles.models import Student
from .models import PresignupPayment, CreditPayment, UnapprovedTransaction, PendingPresignupPayment, PendingCreditPayment, DebtPayment, PendingDebtPayment
from shop.models import CreditPrice, CreditPromotion
from schedules.models import PrivatePackPurchased
from profiles.models import Student
# from lessons.models import PrivatePack
from django.utils.text import slugify


from django.contrib.auth.decorators import login_required
from schedules.decorators import allowed_users, privacy_policies_required
from django.conf import settings
from .utils import md5_string
import decimal
from django.contrib.auth import get_user_model

from django.http import HttpResponseBadRequest
# Create your views here.

User = get_user_model()


def payu_presignup_response(request):
    referenceCode = request.GET.get('referenceCode')
    transactionState = request.GET.get('transactionState')
    transactionId = request.GET.get('transactionId')
    processingDate = request.GET.get('processingDate')
    buyerEmail = request.GET.get('buyerEmail')
    TX_VALUE = request.GET.get('TX_VALUE')
    currency = request.GET.get('currency')
    merchantId = request.GET.get('merchantId')
    rx_signature = request.GET.get('signature')
    Txstate = request.GET.get("lapTransactionState")
    # signature_string = "ApiKey~merchant_id~referenceCode~New_value~currency~transactionState"

    # https://www.knowledgehut.com/blog/programming/python-rounding-numbers
    # https://www.scaler.com/topics/round-function-in-python/
    # from decimal import Decimal
    # print(Decimal("150.34").quantize(Decimal("1.0")))
    # Rounding a Decimal number is
    # done with the .quantize() function
    # "1.0" in .quantize() determines the
    # number of decimal places to round the number

    new_TX_VALUE =  decimal.Decimal(TX_VALUE).quantize(decimal.Decimal('1.0'), rounding=decimal.ROUND_HALF_EVEN)    
    payu_config = settings.PAYU_CONFIG
    payu_ApiKey = payu_config.get('ApiKey')
    # signature =  "ApiKey~merchantId~referenceCode~new_value~currency~transactionState"
    signature = md5_string(f"{payu_ApiKey}~{merchantId}~{referenceCode}~{new_TX_VALUE}~{currency}~{transactionState}")


    # if not User.objects.filter(email=buyerEmail).exists():
    if not PresignupPayment.objects.filter(referenceCode=referenceCode).exists() \
            and not CreditPayment.objects.filter(referenceCode=referenceCode).exists() \
            and not PendingPresignupPayment.objects.filter(referenceCode=referenceCode).exists()\
            and not UnapprovedTransaction.objects.filter(referenceCode=referenceCode).exists():

        if rx_signature == signature:
            if transactionState == '4':
                # Txstate = "4 - Transaction approved"
                try:
                    # register presignup
                    presignup = Presignup.objects.get(email=buyerEmail)
                    password = User.objects.make_random_password() # generate any pass for create the user
                    new_user = User.objects.create_user(email=buyerEmail, role='student', first_name=presignup.first_name, last_name=presignup.last_name)
                    new_user.set_password(password)

                    # save presignup payments
                    credit_price = CreditPrice.objects.get().price
                    quantity = round(float(TX_VALUE) / float(credit_price))
                    st = Student.objects.get(user__email=buyerEmail)
                    st.level = presignup.level
                    st.balance = st.balance + quantity
                    st.save()

                    PresignupPayment.objects.create(
                        student=st,
                        credit_quantity=quantity, #presignup.credit_quantity,
                        first_name=presignup.first_name,
                        last_name=presignup.last_name,
                        referenceCode=referenceCode,
                        transactionState=transactionState+ '-' +Txstate,
                        transactionId=transactionId,
                        processingDate=processingDate,
                        price=TX_VALUE
                        )

                    Presignup.objects.get(email=buyerEmail).delete()
                except:
                    pass

                context = {

                }

                return render(request, 'payment/presignup_completed.html', context)
            elif transactionState == '7' \
            or transactionState == '10' \
            or transactionState == '12'\
            or  transactionState == '14'\
            or transactionState == '15'\
            or transactionState == '18':
                # Txstate = "4 - Transaction approved"
                try:
                    presignup = Presignup.objects.get(email=buyerEmail)

                    PendingPresignupPayment.objects.create(
                        email=presignup.email,
                        credit_quantity=presignup.credit_quantity,
                        first_name=presignup.first_name,
                        last_name=presignup.last_name,
                        referenceCode=referenceCode,
                        transactionState=transactionState+ '-' +Txstate,
                        transactionId=transactionId,
                        processingDate=processingDate,
                        price=TX_VALUE
                        )

                except:
                    pass

                context = {

                }

                return render(request, 'payment/presignup_completed.html', context)

            else:

                try:
                    UnapprovedTransaction.objects.create(
                            email=buyerEmail,
                            referenceCode=referenceCode,
                            transactionState=Txstate,
                            transactionId=transactionId,
                            processingDate=processingDate,
                            price=TX_VALUE,
                        )
                except:
                    pass

                context = {
                    'Txstate': Txstate
                }
                return render(request, 'payment/presignup_failure.html', context)

    else:
        context = {
            'Txstate': "Duplicated transaction" 
        }
        return render(request, 'payment/presignup_failure.html', context)
    
    context = {
        'Txstate': 'Unknown'
    }
    # return render(request, 'payment/response.html', context)
    return render(request, 'payment/presignup_failure.html', context)
    # return redirect(reverse('payment:payu_completed', kwargs=context))



@login_required
@allowed_users(allowed_roles=['student'])
@privacy_policies_required()
def payu_student_response(request):
    referenceCode = request.GET.get('referenceCode')
    transactionState = request.GET.get('transactionState')
    transactionId = request.GET.get('transactionId')
    processingDate = request.GET.get('processingDate')
    buyerEmail = request.GET.get('buyerEmail')
    TX_VALUE = request.GET.get('TX_VALUE')
    currency = request.GET.get('currency')
    merchantId = request.GET.get('merchantId')
    rx_signature = request.GET.get('signature')
    Txstate = request.GET.get("lapTransactionState")

    new_TX_VALUE =  decimal.Decimal(TX_VALUE).quantize(decimal.Decimal('1.0'), rounding=decimal.ROUND_HALF_EVEN)    
    payu_config = settings.PAYU_CONFIG
    payu_ApiKey = payu_config.get('ApiKey')
    # signature =  "ApiKey~merchantId~referenceCode~new_value~currency~transactionState"
    signature = md5_string(f"{payu_ApiKey}~{merchantId}~{referenceCode}~{new_TX_VALUE}~{currency}~{transactionState}")

    if not PresignupPayment.objects.filter(referenceCode=referenceCode).exists() \
            and not CreditPayment.objects.filter(referenceCode=referenceCode).exists() \
            and not UnapprovedTransaction.objects.filter(referenceCode=referenceCode).exists():

        
        if rx_signature == signature:
            if transactionState == '4':
                # Txstate = "Transaction approved"

                try:
                    # save student payments
                    credit_price = CreditPrice.objects.get().price
                    quantity = round(float(TX_VALUE) / float(credit_price))
                    st = Student.objects.get(user__email=buyerEmail)
                    CreditPayment.objects.create(
                        referenceCode=referenceCode,
                        transactionState=transactionState+ '-' +Txstate,
                        transactionId=transactionId,
                        processingDate=processingDate,
                        price=TX_VALUE,
                        student=st,
                        credit_quantity=quantity
                        )
                    st.balance = st.balance + quantity
                    st.save()

                except:
                    pass

                context = {
                    'txstate': slugify(Txstate)
                }

                return redirect(reverse('shop:payu_completed', kwargs=context))

            elif transactionState == '7' \
            or transactionState == '10' \
            or transactionState == '12'\
            or transactionState == '14'\
            or transactionState == '15'\
            or transactionState == '18':
                try:
                    credit_price = CreditPrice.objects.get().price
                    quantity = round(float(TX_VALUE) / float(credit_price))
                    st = Student.objects.get(user__email=buyerEmail)

                    PendingCreditPayment.objects.create(
                        referenceCode=referenceCode,
                        transactionState=transactionState+ '-' +Txstate,
                        transactionId=transactionId,
                        processingDate=processingDate,
                        price=TX_VALUE,
                        student=st,
                        credit_quantity=quantity
                        )
                    # st.balance = st.balance + quantity
                    st.save()

                except:
                    pass

                context = {
                    'txstate': slugify(Txstate)
                }

                return redirect(reverse('shop:payu_completed', kwargs=context))

            else:

                try:
                    UnapprovedTransaction.objects.create(
                            email=buyerEmail,
                            referenceCode=referenceCode,
                            transactionState=Txstate,
                            transactionId=transactionId,
                            processingDate=processingDate,
                            price=TX_VALUE,
                        )
                except:
                    pass

                context = {
                    'txstate': slugify(Txstate)
                }
                return redirect(reverse('shop:payu_failure', kwargs=context))

    else:
        context = {
            'txstate': slugify("duplicated transaction")
        }
        return redirect(reverse('shop:payu_failure', kwargs=context))
    context = {
        'txstate': slugify("unknown")
    }
    return redirect(reverse('shop:payu_failure', kwargs=context))
    

@login_required
@allowed_users(allowed_roles=['student'])
@privacy_policies_required()
def payu_promotion_response(request):
    referenceCode = request.GET.get('referenceCode')
    transactionState = request.GET.get('transactionState')
    transactionId = request.GET.get('transactionId')
    processingDate = request.GET.get('processingDate')
    buyerEmail = request.GET.get('buyerEmail')
    TX_VALUE = request.GET.get('TX_VALUE')
    currency = request.GET.get('currency')
    merchantId = request.GET.get('merchantId')
    rx_signature = request.GET.get('signature')
    Txstate = request.GET.get("lapTransactionState")

    # print(Txstate)

    new_TX_VALUE =  decimal.Decimal(TX_VALUE).quantize(decimal.Decimal('1.0'), rounding=decimal.ROUND_HALF_EVEN)    
    payu_config = settings.PAYU_CONFIG
    payu_ApiKey = payu_config.get('ApiKey')
    # signature =  "ApiKey~merchantId~referenceCode~new_value~currency~transactionState"
    signature = md5_string(f"{payu_ApiKey}~{merchantId}~{referenceCode}~{new_TX_VALUE}~{currency}~{transactionState}")

    if not PresignupPayment.objects.filter(referenceCode=referenceCode).exists() \
            and not CreditPayment.objects.filter(referenceCode=referenceCode).exists() \
            and not UnapprovedTransaction.objects.filter(referenceCode=referenceCode).exists():

        
        promotion = CreditPromotion.objects.get(price=TX_VALUE)
        full_credits = promotion.credits + promotion.additional_credits
        if rx_signature == signature:
            if transactionState == '4':
                # Txstate = "Transaction approved"

                try:
                    # save student payments
                    # credit_price = CreditPrice.objects.get().price
                    # quantity = round(float(TX_VALUE) / float(credit_price))
                    st = Student.objects.get(user__email=buyerEmail)
                    CreditPayment.objects.create(
                        referenceCode=referenceCode,
                        transactionState=transactionState+ '-' +Txstate,
                        transactionId=transactionId,
                        processingDate=processingDate,
                        price=TX_VALUE,
                        student=st,
                        credit_quantity=full_credits
                        )
                    st.balance = st.balance + full_credits
                    st.save()

                except:
                    pass

                context = {
                    'txstate': slugify(Txstate)
                }

                return redirect(reverse('shop:payu_completed', kwargs=context))

            elif transactionState == '7' \
            or transactionState == '10' \
            or transactionState == '12'\
            or transactionState == '14'\
            or transactionState == '15'\
            or transactionState == '18':
                try:
                    # credit_price = CreditPrice.objects.get().price
                    # quantity = round(float(TX_VALUE) / float(credit_price))
                    st = Student.objects.get(user__email=buyerEmail)

                    PendingCreditPayment.objects.create(
                        referenceCode=referenceCode,
                        transactionState=transactionState+ '-' +Txstate,
                        transactionId=transactionId,
                        processingDate=processingDate,
                        price=TX_VALUE,
                        student=st,
                        credit_quantity=full_credits
                        )
                    # st.balance = st.balance + quantity
                    st.save()

                except:
                    pass

                context = {
                    'txstate': slugify(Txstate)
                }

                return redirect(reverse('shop:payu_completed', kwargs=context))

            else:

                try:
                    UnapprovedTransaction.objects.create(
                            email=buyerEmail,
                            referenceCode=referenceCode,
                            transactionState=Txstate,
                            transactionId=transactionId,
                            processingDate=processingDate,
                            price=TX_VALUE,
                        )
                except:
                    pass

                context = {
                    'txstate': slugify(Txstate)
                }
                return redirect(reverse('shop:payu_failure', kwargs=context))

    else:
        context = {
            'txstate': slugify("duplicated transaction")
        }
        return redirect(reverse('shop:payu_failure', kwargs=context))
    context = {
        'txstate': slugify("unknown")
    }
    return redirect(reverse('shop:payu_failure', kwargs=context))
    

# def payu_student_confirmation(request):
#     return HttpResponseBadRequest() # show a blank html



def payu_debt_response(request):
    referenceCode = request.GET.get('referenceCode')
    transactionState = request.GET.get('transactionState')
    transactionId = request.GET.get('transactionId')
    processingDate = request.GET.get('processingDate')
    buyerEmail = request.GET.get('buyerEmail')
    TX_VALUE = request.GET.get('TX_VALUE')
    currency = request.GET.get('currency')
    merchantId = request.GET.get('merchantId')
    rx_signature = request.GET.get('signature')
    Txstate = request.GET.get("lapTransactionState")

    new_TX_VALUE =  decimal.Decimal(TX_VALUE).quantize(decimal.Decimal('1.0'), rounding=decimal.ROUND_HALF_EVEN)    
    payu_config = settings.PAYU_CONFIG
    payu_ApiKey = payu_config.get('ApiKey')
    # signature =  "ApiKey~merchantId~referenceCode~new_value~currency~transactionState"
    signature = md5_string(f"{payu_ApiKey}~{merchantId}~{referenceCode}~{new_TX_VALUE}~{currency}~{transactionState}")


    # if not User.objects.filter(email=buyerEmail).exists():
    if not DebtPayment.objects.filter(referenceCode=referenceCode).exists():

        if rx_signature == signature:
            if transactionState == '4':
                # Txstate = "4 - Transaction approved"
                try:
                     # save student payments
                    credit_price = CreditPrice.objects.get().price
                    quantity = round(float(TX_VALUE) / float(credit_price))
                    st = Student.objects.get(user__email=buyerEmail)
                    DebtPayment.objects.create(
                        referenceCode=referenceCode,
                        transactionState=transactionState+ '-' +Txstate,
                        transactionId=transactionId,
                        processingDate=processingDate,
                        price=TX_VALUE,
                        student=st,
                        )
                    st.user.is_active = True
                    st.pending_debt = 0.0
                    st.debt_message = ''
                    st.user.save()
                    st.save()
                except:
                    pass

                context = {

                }

                return render(request, 'payment/debt_completed.html', context)

            elif transactionState == '7' \
            or transactionState == '10' \
            or transactionState == '12'\
            or transactionState == '14'\
            or transactionState == '15'\
            or transactionState == '18':
                try:
                    # credit_price = CreditPrice.objects.get().price
                    # quantity = round(float(TX_VALUE) / float(credit_price))
                    st = Student.objects.get(user__email=buyerEmail)

                    PendingDebtPayment.objects.create(
                        referenceCode=referenceCode,
                        transactionState=transactionState+ '-' +Txstate,
                        transactionId=transactionId,
                        processingDate=processingDate,
                        price=TX_VALUE,
                        student=st,
                        )
                    # st.balance = st.balance + quantity
                    st.save()

                except:
                    pass

                context = {
                    'txstate': slugify(Txstate)
                }

                return redirect(reverse('shop:payu_completed', kwargs=context))

            else:
                try:
                    UnapprovedTransaction.objects.create(
                            email=buyerEmail,
                            referenceCode=referenceCode,
                            transactionState=Txstate,
                            transactionId=transactionId,
                            processingDate=processingDate,
                            price=TX_VALUE,
                        )
                except:
                    pass

                context = {
                    'Txstate': Txstate
                }
                return render(request, 'payment/presignup_failure.html', context)

    else:
        context = {
            'Txstate': "Duplicated transaction" 
        }
        return render(request, 'payment/presignup_failure.html', context)
    
    context = {
        'Txstate': 'Unknown'
    }
    # return render(request, 'payment/response.html', context)
    return render(request, 'payment/presignup_failure.html', context)
    # return redirect(reverse('payment:payu_completed', kwargs=context))