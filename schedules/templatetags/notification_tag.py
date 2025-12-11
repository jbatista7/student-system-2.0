from django import template
from django.utils import timezone
import datetime
from schedules.models import PrivatePackPurchased, PrivateBooking, GroupBooking

# urls
#https://stackoverflow.com/questions/19780082/how-to-make-timefield-timezone-aware
#https://www.geeksforgeeks.org/how-to-make-a-timezone-aware-datetime-object-in-python/
#https://riptutorial.com/python/example/4540/constructing-timezone-aware-datetimes
#https://pynative.com/python-timezone/
#https://howchoo.com/g/ywi5m2vkodk/working-with-datetime-objects-and-timezones-in-python
# https://til.simonwillison.net/django/show-timezone-in-django-admin
#https://foroayuda.es/django-1-4-timezone-now-frente-a-datetime-datetime-now/
#https://stackoverflow.com/questions/10783864/django-1-4-timezone-now-vs-datetime-datetime-now
#https://pythonguides.com/python-django-set-timezone/
#https://stackoverflow.com/questions/29311354/how-to-set-the-timezone-in-django

from django.utils.dateparse import parse_datetime
import pytz
from django.conf import settings
from profiles.models import Student, Teacher

register = template.Library()

@register.simple_tag
def get_student_notifications(user):
    LT = pytz.timezone(str(settings.TIME_ZONE))
    time_zone = str(timezone.get_default_timezone())
    if Student.objects.filter(user_id=user.id).exists():
        student = Student.objects.get(user_id=user.id)
        time_zone = str(student.timezone)
    private_booking = PrivateBooking.objects.filter(student__user_id=user)
    group_booking = GroupBooking.objects.filter(students__user_id=user.id, status='ongoing')
    zero_day =datetime.timedelta(days=0)
    six_days = datetime.timedelta(days=6)
    now = datetime.datetime.now(timezone.get_default_timezone())
    group_notifications = []
    for booking in group_booking:
        teacher = booking.teacher
        LT = pytz.timezone(str(teacher.timezone))
        for week_day in range(7):
            next_date = now + datetime.timedelta(days=week_day)
            # print(n)
            if next_date.weekday() == 0 and booking.monday:
                # new_date_aware = timezone.make_aware(next_date, timezone=pytz.timezone(settings.TIME_ZONE))
                monday = LT.localize(datetime.datetime.combine(next_date, booking.monday)).astimezone(pytz.timezone(time_zone))
                group_notifications.append(['g', booking.group_pack.name, monday])
            elif next_date.weekday() == 1 and booking.tuesday:
                #https://stackoverflow.com/questions/12642005/
                tuesday = LT.localize(datetime.datetime.combine(next_date, booking.tuesday)).astimezone(pytz.timezone(time_zone))
                group_notifications.append(['g', booking.group_pack.name, tuesday])
                # print(days[(next_date).weekday()])
            elif next_date.weekday() == 2 and booking.wednesday:
                wednesday = LT.localize(datetime.datetime.combine(next_date, booking.wednesday)).astimezone(pytz.timezone(time_zone)) #https://stackoverflow.com/questions/12642005/python-merge-time-and-date
                group_notifications.append(['g', booking.group_pack.name, wednesday])
            elif next_date.weekday() == 3 and booking.thursday:
                thursday = LT.localize(datetime.datetime.combine(next_date, booking.thursday)).astimezone(pytz.timezone(time_zone)) #https://stackoverflow.com/questions/12642005/python-merge-time-and-date
                group_notifications.append(['g', booking.group_pack.name, thursday])
            elif next_date.weekday() == 4 and booking.friday:
                friday = LT.localize(datetime.datetime.combine(next_date, booking.friday)).astimezone(pytz.timezone(time_zone)) #https://stackoverflow.com/questions/12642005/python-merge-time-and-date
                group_notifications.append(['g', booking.group_pack.name, friday])
            elif next_date.weekday() == 5 and booking.saturday:
                saturday = LT.localize(datetime.datetime.combine(next_date, booking.saturday)).astimezone(pytz.timezone(time_zone)) #https://stackoverflow.com/questions/12642005/python-merge-time-and-date
                group_notifications.append(['g', booking.group_pack.name, saturday])
            elif next_date.weekday() == 6 and booking.sunday:
                sunday = LT.localize(datetime.datetime.combine(next_date, booking.sunday)).astimezone(pytz.timezone(time_zone)) #https://stackoverflow.com/questions/12642005/python-merge-time-and-date
                group_notifications.append(['g', booking.group_pack.name, sunday])


        # time_diference = booking.date - now
    private_notifications =  []
    for booking in private_booking:
        time_diference = booking.date - now
        if time_diference > zero_day and time_diference < six_days:
            private_notifications.append(['p', booking.student.level, LT.normalize(booking.date).astimezone(timezone.get_default_timezone())])

    group_notifications.extend(private_notifications)
    # Sort the list using key
    #https://www.programiz.com/python-programming/methods/list/sort
    # https://learnpython.com/blog/sort-alphabetically-in-python/

    # sort list with key
    group_notifications.sort(key=lambda date: date[2])
    return group_notifications 


@register.simple_tag
def get_teacher_notifications(user):    
    LT = pytz.timezone(str(settings.TIME_ZONE))  
    time_zone = str(timezone.get_default_timezone())
    if Teacher.objects.filter(user_id=user.id).exists():
        teacher = Teacher.objects.get(user_id=user.id)
        # time_zone = str(teacher.timezone)  
    private_booking = PrivateBooking.objects.filter(teacher__user_id=user)
    group_booking = GroupBooking.objects.filter(teacher__user_id=user.id, status='ongoing')
    zero_day =datetime.timedelta(days=0)
    six_days = datetime.timedelta(days=6)
    now = datetime.datetime.now(timezone.get_default_timezone())
    group_notifications = []
    for booking in group_booking:
        for week_day in range(7):
            next_date = now + datetime.timedelta(days=week_day)
            # print(n)
            if next_date.weekday() == 0 and booking.monday:
                # new_date_aware = timezone.make_aware(next_date, timezone=pytz.timezone(settings.TIME_ZONE))
                monday = LT.localize(datetime.datetime.combine(next_date, booking.monday)).astimezone(pytz.timezone(time_zone))
                group_notifications.append(['g', booking.group_pack.name, monday])
            elif next_date.weekday() == 1 and booking.tuesday:
                #https://stackoverflow.com/questions/12642005/
                tuesday = LT.localize(datetime.datetime.combine(next_date, booking.tuesday)).astimezone(pytz.timezone(time_zone))
                group_notifications.append(['g', booking.group_pack.name, tuesday])
                # print(days[(next_date).weekday()])
            elif next_date.weekday() == 2 and booking.wednesday:
                wednesday = LT.localize(datetime.datetime.combine(next_date, booking.wednesday)).astimezone(pytz.timezone(time_zone)) #https://stackoverflow.com/questions/12642005/python-merge-time-and-date
                group_notifications.append(['g', booking.group_pack.name, wednesday])
            elif next_date.weekday() == 3 and booking.thursday:
                thursday = LT.localize(datetime.datetime.combine(next_date, booking.thursday)).astimezone(pytz.timezone(time_zone)) #https://stackoverflow.com/questions/12642005/python-merge-time-and-date
                group_notifications.append(['g', booking.group_pack.name, thursday])
            elif next_date.weekday() == 4 and booking.friday:
                friday = LT.localize(datetime.datetime.combine(next_date, booking.friday)).astimezone(pytz.timezone(time_zone)) #https://stackoverflow.com/questions/12642005/python-merge-time-and-date
                group_notifications.append(['g', booking.group_pack.name, friday])
            elif next_date.weekday() == 5 and booking.saturday:
                saturday = LT.localize(datetime.datetime.combine(next_date, booking.saturday)).astimezone(pytz.timezone(time_zone)) #https://stackoverflow.com/questions/12642005/python-merge-time-and-date
                group_notifications.append(['g', booking.group_pack.name, saturday])
            elif next_date.weekday() == 6 and booking.sunday:
                sunday = LT.localize(datetime.datetime.combine(next_date, booking.sunday)).astimezone(pytz.timezone(time_zone)) #https://stackoverflow.com/questions/12642005/python-merge-time-and-date
                group_notifications.append(['g', booking.group_pack.name, sunday])


        # time_diference = booking.date - now
    private_notifications =  []
    time_zone = str(teacher.timezone)
    for booking in private_booking:

        date_time = booking.date.astimezone(pytz.timezone(str(settings.TIME_ZONE)))
        date_time_no_timezone = date_time.replace(tzinfo=None)
        str_date_time_no_timezone = date_time_no_timezone.strftime("%Y-%m-%d %H:%M:%S")

        date_aware_student = timezone.make_aware(parse_datetime(str_date_time_no_timezone), pytz.timezone(str(booking.student.timezone)))


        time_diference = date_aware_student - now
        if time_diference > zero_day and time_diference < six_days:
            private_notifications.append(['p', booking.student.level, LT.normalize(date_aware_student).astimezone(pytz.timezone(time_zone))])

    group_notifications.extend(private_notifications)
    # Sort the list using key
    #https://www.programiz.com/python-programming/methods/list/sort

    # sort list with key
    group_notifications.sort(key=lambda date: date[2])
    return group_notifications 