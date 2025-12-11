from decimal import ROUND_HALF_EVEN
import hashlib
import json


CURRENCY_CHOICES = {
        ("ARS", "Argentine Peso"),
        ("BRL", "Brazilian Real"),
        ("CLP", "Chilean Peso"),
        ("COP", "Colombian Peso"),
        ("MXN", "Mexican Peso"),
        ("PEN", "Peruvian Nuevo Sol"),
        ("USD", "US Dollar"),
    }


def md5_string(value):
    return hashlib.md5(value.encode()).hexdigest()

def sha256_string(value):
    return hashlib.sha256(value.encode()).hexdigest()

def json_string(value):
    return json.dumps(value)
