from django import template
import hashlib
import json
from shop.models import CreditPrice, CreditPromotion

register = template.Library()

#
# {{ "some identifier"|md5 }}
# g87g98ht02497hg349ugh3409h34
#
@register.filter(name='md5')
def md5_string(value):
    return hashlib.md5(value.encode()).hexdigest()


@register.filter(name='sha256')
def sha256_string(value):
    return hashlib.sha256(value.encode()).hexdigest()


@register.filter(name='stringify')
def json_string(value):
    return json.dumps(value)


@register.simple_tag
def get_credit():
    credit = CreditPrice.objects.get()
    return credit


@register.simple_tag
def promotion_state():
    credit = CreditPrice.objects.get()
    return credit.active_promotion

@register.filter
def get_filename(value, separator="/"):
    explode = value.split(separator)[-1]
    # if explode.endswith('.pdf'):
    #     explode = explode[:-4]
    return explode.replace("_", " ")


@register.filter
def convert_byte_to_mib(value):
    # mib
    # Mebibyte a Byte 1 mebibyte = 1 MiB = 220 bytes = 1 048 576 bytes.
    mib = value / 1048576
    return round(mib, 2)