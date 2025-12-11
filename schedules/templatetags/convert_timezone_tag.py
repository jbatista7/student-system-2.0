from django import template
from django.utils import timezone
import pytz
import datetime
from django.utils.dateparse import parse_datetime
from schedules.models import PrivatePackPurchased, PrivateBooking, GroupBooking
from django.conf import settings
from profiles.models import Student, Teacher

register = template.Library()

@register.simple_tag
def convert_to_user_timezone(aware_date_time, user, student_or_teacher=None):
    newdatetime = ''
    if user.role == 'student':
        date_time = aware_date_time.astimezone(pytz.timezone(str(settings.TIME_ZONE)))
        # https://www.geeksforgeeks.org/how-to-remove-timezone-information-from-datetime-object-in-python/
        date_time_no_timezone = date_time.replace(tzinfo=None)
        # https://www.programiz.com/python-programming/datetime/strftime
        str_date_time_no_timezone = date_time_no_timezone.strftime("%Y-%m-%d %H:%M:%S")

        date_aware_teacher = timezone.make_aware(parse_datetime(str_date_time_no_timezone), pytz.timezone(str(student_or_teacher.timezone)))
        newdatetime = date_aware_teacher.astimezone(pytz.timezone(str(user.student.timezone)))
        # newdatetime = new_date_aware.astimezone(pytz.timezone(str(user.student.timezone)))
    elif user.role == 'teacher':
        date_time = aware_date_time.astimezone(pytz.timezone(str(settings.TIME_ZONE)))
        # https://www.geeksforgeeks.org/how-to-remove-timezone-information-from-datetime-object-in-python/
        date_time_no_timezone = date_time.replace(tzinfo=None)
        # https://www.programiz.com/python-programming/datetime/strftime
        str_date_time_no_timezone = date_time_no_timezone.strftime("%Y-%m-%d %H:%M:%S")

        date_aware_student = timezone.make_aware(parse_datetime(str_date_time_no_timezone), pytz.timezone(str(student_or_teacher.timezone)))
        newdatetime = date_aware_student.astimezone(pytz.timezone(str(user.teacher.timezone)))
    return newdatetime

@register.simple_tag
def default_timezone(aware_date_time):
    newdatetime = ''
    newdatetime = aware_date_time.astimezone(timezone.get_default_timezone())
    return newdatetime

@register.simple_tag
def weekdays_timezone(sunday, monday, tuesday, wednesday, thursday, friday, saturday, user, teacher=None):
    LT = pytz.timezone(str(settings.TIME_ZONE))
    time_zone = str(timezone.get_default_timezone())
    if user.role == 'student':
        LT = pytz.timezone(str(teacher.timezone))
        time_zone = str(user.student.timezone)
    # elif user.role == 'teacher':
    #     time_zone = str(user.teacher.timezone)
        # newdatetime = aware_date_time.astimezone(pytz.timezone(str(user.teacher.timezone)))
    now = datetime.datetime.now(timezone.get_default_timezone())
    group_notifications = {}
    for week_day in range(7):
        next_date = now + datetime.timedelta(days=week_day)
        if next_date.weekday() == 0 and monday:
            monday = LT.localize(datetime.datetime.combine(next_date, monday)).astimezone(pytz.timezone(time_zone))
            group_notifications['monday']=monday
        elif next_date.weekday() == 1 and tuesday:
            tuesday = LT.localize(datetime.datetime.combine(next_date, tuesday)).astimezone(pytz.timezone(time_zone))
            group_notifications['tuesday']=tuesday
        elif next_date.weekday() == 2 and wednesday:
            wednesday = LT.localize(datetime.datetime.combine(next_date, wednesday)).astimezone(pytz.timezone(time_zone)) 
            group_notifications['wednesday']=wednesday
        elif next_date.weekday() == 3 and thursday:
            thursday = LT.localize(datetime.datetime.combine(next_date, thursday)).astimezone(pytz.timezone(time_zone)) 
            group_notifications['thursday']=thursday
        elif next_date.weekday() == 4 and friday:
            friday = LT.localize(datetime.datetime.combine(next_date, friday)).astimezone(pytz.timezone(time_zone)) 
            group_notifications['friday']=friday
        elif next_date.weekday() == 5 and saturday:
            saturday = LT.localize(datetime.datetime.combine(next_date, saturday)).astimezone(pytz.timezone(time_zone)) 
            group_notifications['saturday']=saturday
        elif next_date.weekday() == 6 and sunday:
            sunday = LT.localize(datetime.datetime.combine(next_date, sunday)).astimezone(pytz.timezone(time_zone)) 
            group_notifications['sunday']=sunday

    #group_notifications.sort(key=lambda date: date[2])
    return group_notifications
