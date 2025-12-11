from decimal import ROUND_HALF_EVEN
import hashlib
import json

import random
import string

from django.contrib.sites.shortcuts import get_current_site
from django.utils.functional import SimpleLazyObject

from payment.models import PresignupPayment, CreditPayment, UnapprovedTransaction, DebtPayment

CURRENCY_CHOICES = {
        ("ARS", "Argentine Peso"),
        ("BRL", "Brazilian Real"),
        ("CLP", "Chilean Peso"),
        ("COP", "Colombian Peso"),
        ("MXN", "Mexican Peso"),
        ("PEN", "Peruvian Nuevo Sol"),
        ("USD", "US Dollar"),
    }


required_data = {
    "payu_request": ['txnid', 'amount', 'productinfo', 'firstname', 'email'],
    "payu_payment_resp": ['transaction_ids'],
    "cashfree_request": ['order_id', 'amount', 'name', 'phone', 'email']
}


def md5_string(value):
    return hashlib.md5(value.encode()).hexdigest()

def sha256_string(value):
    return hashlib.sha256(value.encode()).hexdigest()

def json_string(value):
    return json.dumps(value)


def site(request):
    site = SimpleLazyObject(lambda: get_current_site(request))
    protocol = 'https' if request.is_secure() else 'http'

    return {
        'site': site,
        'site_root': SimpleLazyObject(lambda: "{0}://{1}".format(protocol, site.domain)),
    }


def random_string_generator(size=20, chars=string.ascii_lowercase + string.digits):
# def random_string_generator(size=10, chars=string.ascii_lowercase + string.digits):
    return ''.join(random.choice(chars) for _ in range(size))


def unique_referencecode_id_generator(st_id, model_name): # student id for register, email for presignup
    # http://www.learningaboutelectronics.com/Articles/How-to-generate-a-random-unique-order-id-with-Python-in-Django.php
    id = str(st_id)
    code= random_string_generator()
    refCode = ''
    refCode = 'OnlineClassesRef-' + id + '-' + code

    if model_name == 'PresignupPayment':

        qs_exists = PresignupPayment.objects.filter(referenceCode=refCode).exists() \
            or UnapprovedTransaction.objects.filter(referenceCode=refCode).exists()
            
        if qs_exists:
            return unique_referencecode_id_generator(id, model_name)

    elif model_name == 'CreditPayment':

        qs_exists = CreditPayment.objects.filter(referenceCode=refCode).exists() \
            or UnapprovedTransaction.objects.filter(referenceCode=refCode).exists()

        if qs_exists:
            return unique_referencecode_id_generator(id, model_name)

    elif model_name == 'PromotionPayment':

        qs_exists = CreditPayment.objects.filter(referenceCode=refCode).exists() \
            or UnapprovedTransaction.objects.filter(referenceCode=refCode).exists()

        if qs_exists:
            return unique_referencecode_id_generator(id, model_name)

    elif model_name == 'DebtPayment':

        qs_exists = DebtPayment.objects.filter(referenceCode=refCode).exists() \
            or UnapprovedTransaction.objects.filter(referenceCode=refCode).exists()

        if qs_exists:
            return unique_referencecode_id_generator(id, model_name)

    if refCode:
        return refCode

    return code
