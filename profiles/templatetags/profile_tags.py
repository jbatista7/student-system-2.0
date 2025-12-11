from django import template
from profiles.models import Student, Teacher
import pytz

register = template.Library()

@register.simple_tag
def get_profile(request):
    if request.user.is_authenticated:
        if Student.objects.filter(user_id=request.user.id).exists():
            return Student.objects.get(user_id=request.user.id)
        elif Teacher.objects.filter(user_id=request.user.id).exists():
            return Teacher.objects.get(user_id=request.user.id)
    else:
        return None

@register.simple_tag
def get_country(request):
    if request.user.is_authenticated:
        if Student.objects.filter(user_id=request.user.id).exists():
            student = Student.objects.get(user_id=request.user.id)
            return timezone_to_country(str(student.timezone))
        elif Teacher.objects.filter(user_id=request.user.id).exists():
            teacher = Teacher.objects.get(user_id=request.user.id)
            return timezone_to_country(str(teacher.timezone))
    else:
        return None


def timezone_to_country(timezone):
    countries = pytz.country_names
    country_timezones = pytz.country_timezones
    country = ''

    for countrycode in country_timezones:
        timezones = country_timezones[countrycode]
        for zone in timezones:
            if timezone == zone:
                country = countries[countrycode]

    # https://www.techiedelight.com/es/find-difference-between-lists-python/
    # diff = [x for x in first if x not in second]
    # for countrycode in country_timezones:
    #     print(countrycode)
    return country
# https://stackoverflow.com/questions/13020690/get-country-code-for-timezone-using-pytz
# from pytz import country_timezones

# timezone_country = {}
# for countrycode in country_timezones:
#     timezones = country_timezones[countrycode]
#     for timezone in timezones:
#         timezone_country[timezone] = countrycode