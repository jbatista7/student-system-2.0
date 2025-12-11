from ast import Or
from telnetlib import STATUS
from django import template
from schedules.models import PrivatePackPurchased, PrivateBooking, GroupBooking
from profiles.models import Student


register = template.Library()

@register.simple_tag
def get_balance_percent(user_id):
    balance = 0
    finished = 0

    purchased_packs = PrivatePackPurchased.objects.filter(student__user_id=user_id)
    finished = PrivateBooking.objects.filter(student__user_id=user_id, status='finished').count()

    for p in purchased_packs:
        balance += p.pack.number_of_lessons
    try:
        percent = (100 * finished) / balance
        if (balance - finished) <= 1 and percent < 90:
            percent = 90
    except:
        percent = 90

    return percent


@register.simple_tag
def get_student_credit(user_id):    
    credits = 0
    try:
        credits = Student.objects.get(user_id=user_id).balance
    except:
        pass
    return credits

@register.simple_tag
def get_student_grupal(user_id):
    groupbooking_open = GroupBooking.objects.filter(students__user_id=user_id, status='open')
    groupbooking_ongoing = GroupBooking.objects.filter(students__user_id=user_id, status='ongoing')
    if groupbooking_open or groupbooking_ongoing:       
        return True
    return False