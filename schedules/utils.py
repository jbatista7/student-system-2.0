import datetime
from django.utils import timezone
from django.contrib.contenttypes.models import ContentType
from .models import GroupBooking

def add_student(id, student, target=None):
    # check for any similar action made in the last minute
    now = timezone.now()
    last_minute = now - datetime.timedelta(seconds=60)
    similar_actions = GroupBooking.objects.filter(id=id, updated__gte=last_minute)
    if not similar_actions:
        # no existing actions found
        # action = GroupBooking(user=user, students=students, target=target)
        # action.save()
        return True
    return False