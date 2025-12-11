from django import template
import datetime

register = template.Library()

@register.simple_tag
def get_year():
    today = datetime.datetime.now()
    return today.year