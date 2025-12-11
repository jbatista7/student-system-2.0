from ast import For
from operator import sub
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import GroupBooking, PrivateBooking, PrivatePackPurchased, GroupAttendance
from lessons.models import PrivatePack
from profiles.models import Teacher, Student
import datetime
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from django.http import JsonResponse
from django.contrib.auth import get_user_model
from .decorators import allowed_users, privacy_policies_required
import pytz
from django.conf import settings
import json

# from math import copysign

User = get_user_model()

one_hour = datetime.timedelta(hours=1)
one_day = datetime.timedelta(days=1)
two_days = datetime.timedelta(days=2)

# Create your views here.

def delete_obj(obj):
    today = timezone.now()
    old_date = obj.date
    time_diference = (old_date - today)

    if time_diference < -one_day:
        obj.delete()

def open_to_ongoing(gb):
    today = timezone.now()
    old_date = gb.start_date
    time_diference = (old_date - today)

    if time_diference <= one_day:
        gb.status = 'ongoing'
        gb.save()

def ongoing_to_finished(gb):
    today = timezone.now()
    old_date = gb.end_date
    time_diference = (old_date - today)

    if time_diference <= -one_day:
        gb.status = 'finished'
        gb.save()


@login_required
@allowed_users(allowed_roles=['teacher'])
@privacy_policies_required()
def get_teacher_privatebooking_data(request):
    user_id = request.user.id
    privatepack_qs = PrivateBooking.objects.filter(teacher__user_id=user_id)
    data = []
    teacher = Teacher.objects.get(user_id=user_id)
    LT = pytz.timezone(str(teacher.timezone))    
    #print(LT)
    for privatepack in privatepack_qs:
        item = {
            'id': privatepack.id,
            'level': str(privatepack.teacher.level),
            'student': str(privatepack.student),
            'lesson_link': privatepack.lesson_link,
            'teacher': privatepack.teacher.user.full_name(),
            'status': privatepack.status,
            'date': LT.normalize(privatepack.date).strftime('%a %h %d, %Y'),
            'time': LT.normalize(privatepack.date).strftime('%I:%M%p'),
        }
        #print(LT.normalize(privatepack.date))
        data.append(item)
    return JsonResponse({'data': data})

@login_required
@allowed_users(allowed_roles=['student'])
@privacy_policies_required()
def get_student_privatebooking_data(request): 
    user_id = request.user.id
    privatepack_qs = PrivateBooking.objects.filter(student__user_id=user_id)    
    data = []
    for privatepack in privatepack_qs:
        item = {
            'id': privatepack.id,
            'level': str(privatepack.teacher.level),
            'student': str(privatepack.student),
            'lesson_link': privatepack.lesson_link,
            'teacher': privatepack.teacher.user.full_name(),
            'status': privatepack.status,
            'date': privatepack.date,
        }
        data.append(item)
    return JsonResponse({'data':data})

@login_required
@allowed_users(allowed_roles=['student'])
@privacy_policies_required()
def get_individual_privatebooking(request, *args, **kwargs):
    individual_privatebooking_id = kwargs.get('task')
    user_id = request.user.id
    individual_privatebooking_qs = PrivateBooking.objects.filter(student__user_id=user_id, id=individual_privatebooking_id)
    data = []
    for individual_privatebooking in individual_privatebooking_qs:
        item = {
            'id': individual_privatebooking.id,
            'level': str(individual_privatebooking.teacher.level),
            'lesson_link': individual_privatebooking.lesson_link,
            'teacher': individual_privatebooking.teacher.user.full_name(),
            'date': individual_privatebooking.date.strftime('%d/%m/%y %H:%M'),
            'status': individual_privatebooking.status,
        }
        data.append(item)
    return JsonResponse({'data': data})

@login_required
@allowed_users(allowed_roles=['student', 'teacher'])
@privacy_policies_required()
def privatebooking_active_view(request, *args, **kwargs):
    role = request.user.get_role()
    user_id = request.user.id

    try:
        groupbooking_qs = GroupBooking.objects.filter(status='open')
        for gb in groupbooking_qs:
            open_to_ongoing(gb)

        groupbooking_qs = GroupBooking.objects.filter(status='ongoing')
        for gb in groupbooking_qs:
            ongoing_to_finished(gb)
    except:
        pass

    if role == 'student':
        task_qs = PrivateBooking.objects.filter(student__user_id=user_id, status='active')
        try:
            for sb in task_qs:
                delete_obj(sb)
        except:
            pass
        context = {
            'task_qs': task_qs, 
        }
        return render(request, 'schedules/student-privatebooking-active.html', context)
    elif role == 'teacher':
        task_qs = PrivateBooking.objects.filter(teacher__user_id=user_id, status='active')
        try:
            for sb in task_qs:
                delete_obj(sb)
        except:
            pass
        context = {
            'task_qs': task_qs, 
        }
        return render(request, 'schedules/teacher-privatebooking-active.html', context)


@login_required
@allowed_users(allowed_roles=['student', 'teacher'])
@privacy_policies_required()
def privatebooking_finished_view(request, *args, **kwargs):
    role = request.user.get_role()
    user_id = request.user.id
    if role == 'student':        
        task_qs = PrivateBooking.objects.filter(student__user_id=user_id, status='finished')
        context = {
            'task_qs': task_qs, 
        }
        return render(request, 'schedules/student-privatebooking-finished.html', context)
    elif role == 'teacher':
        task_qs = PrivateBooking.objects.filter(teacher__user_id=user_id, status='finished')
        context = {
            'task_qs': task_qs, 
        }
        return render(request, 'schedules/teacher-privatebooking-finished.html', context)


@login_required
@allowed_users(allowed_roles=['student'])
@privacy_policies_required()
def get_privatepackpurchased_data(request):
    user_id = request.user.id
    data = []
    active_pack_purchased = PrivatePackPurchased.objects.filter(student__user_id=user_id, status='active')
    private_bookings = PrivateBooking.objects.filter(student__user_id=user_id)
    
    status_private = []
    # private_id = {}
    for p in private_bookings:
        if p.status == 'active':
            item = {
                'id': p.private_pack.id,
                'status': 'active',
            }
        else:
            item = {
                'id': p.private_pack.id,
                'status': 'finished',
            }
        status_private.append(item)

    # private_id = set(item['id'] for item in status_private)

    try:
        for active_pack in active_pack_purchased:
            id = active_pack.id
            number_of_lessons = int(active_pack.pack.number_of_lessons)
            active = status_private.count({'id':id, 'status':'active'})
            finished = status_private.count({'id':id, 'status':'finished'})
            pending = number_of_lessons - (active + finished)
            data.append({
                'id': id,
                'pack_name': str(active_pack.pack.name),
                'level': str(active_pack.pack.level),
                'number_of_lessons': number_of_lessons,
                'active': active,
                'finished': finished,
                'pending': pending,
                })

        # for id in private_id:
        #     pack_purchased = PrivatePackPurchased.objects.get(id=id)
        #     number_of_lessons = int(pack_purchased.pack.number_of_lessons)
        #     active = status_private.count({'id':id, 'status':'active'})
        #     finished = status_private.count({'id':id, 'status':'finished'})
        #     pending = number_of_lessons - (activate + finished)
        #     data.append({
        #         'id': id,
        #         'pack_name': str(pack_purchased.pack.name),
        #         'level': str(pack_purchased.pack.level),
        #         'number_of_lessons': number_of_lessons,
        #         'activate': activate,
        #         'finished': finished,
        #         'pending': pending,
        #         })
    except:
        pass

    # for p in purchased_packs:
    #     item = {
    #         'id': p.pack.id,
    #         'level': str(p.pack.level),
    #         'number_of_lessons': p.pack.number_of_lessons,
    #     }
    #     data.append(item)

    # # automate the boring stuff book
    # count_private = status_private.count({'id':1, 'status':'active'})
    # print(count_private)
    # count = {}
    # for item in status_private:
    #     count.setdefault(item['id'], 0) 
    #     count[item['id']] = count[item['id']] + 1
    # # print(count)
    return JsonResponse({'data': data})

@login_required
@allowed_users(allowed_roles=['student'])
@privacy_policies_required()
def get_privatepack_lessons_data(request, *args, **kwargs):
    selected_pack = kwargs.get('pack')
    obj_pack = PrivatePack.objects.filter(name=selected_pack)
    obj_lessons = []
    for obj in obj_pack:
        obj_lessons = list(obj.lessons.all().values())
    return JsonResponse({'data':obj_lessons})

@login_required
@allowed_users(allowed_roles=['student'])
@privacy_policies_required()
def get_privatepack_teachers_data(request, *args, **kwargs):
    teacher_level = str(kwargs.get('level'))
    teachers = Teacher.objects.filter(level__name__iexact=teacher_level)    
    obj_teachers = []
    for person in teachers:
        obj_teachers.append({
            "user_id": person.user.id,
            "name": person.full_name(),
            "week_days":
                {
                    "sunday": person.sunday,
                    "monday": person.monday,
                    "tuesday": person.tuesday,
                    "wednesday": person.wednesday,
                    "thursday": person.thursday,
                    "friday": person.friday,
                    "saturday": person.saturday,
                }
            ,
            })
    return JsonResponse({'data':obj_teachers})

@login_required
@allowed_users(allowed_roles=['student'])
@privacy_policies_required()
def update_privatebooking(request, pk):
    obj = PrivateBooking.objects.get(pk=pk)
    if request.is_ajax():
        status = request.POST.get('status')
        if status == 'active':
            user_id = request.POST.get('user_id')
            new_student = Student.objects.get(user_id=user_id)
            teacher_user_id = request.POST.get('teacher_user_id')
            new_teacher = Teacher.objects.get(user_id=teacher_user_id)
            new_date = request.POST.get('date')
            new_date_aware = timezone.make_aware(parse_datetime(new_date), timezone.get_default_timezone())
            today = timezone.now()
            old_date = obj.date
            time_diference = (old_date - today)

            teacher_task = PrivateBooking.objects.filter(teacher=new_teacher, date=new_date_aware)
            student_task = PrivateBooking.objects.filter(student=new_student, date=new_date_aware)
            if teacher_task:
                return JsonResponse({'created': False, 'message': 'exists'}, safe=False)
            elif student_task:
                return JsonResponse({'created': False, 'message': 'duplicated task'}, safe=False)

            if time_diference <= two_days and time_diference >= -one_day:
                return JsonResponse({
                    'msg':'Cannot change this booking, less than 48h'
                    })
            else:
                if time_diference < -one_day:
                    obj.delete()
                    return JsonResponse({
                        'msg':'Booking expired'
                        })
                else:
                    obj.date = new_date_aware
                    obj.teacher = new_teacher
                    obj.save()
                    return JsonResponse({
                        'teacher': obj.teacher.full_name(),
                        'date': obj.date
                        })
        else:
            return JsonResponse({
                'msg':'This booking is finished'
            })

@login_required
@allowed_users(allowed_roles=['teacher'])
def finish_privatebooking(request, pk):
    obj = PrivateBooking.objects.get(pk=pk)
    if request.is_ajax():
        hour1 = datetime.timedelta(hours=1)
        today = timezone.now()
        old_date = obj.date
        time_diference = (old_date - today)
        if time_diference < -hour1 and time_diference >= -one_day: 
            obj.status = 'finished'
            obj.save()            
        
        return JsonResponse({
            'status': obj.status,
            })

@login_required
@allowed_users(allowed_roles=['student'])
@privacy_policies_required()
def delete_privatebooking(request, pk):
    obj = PrivateBooking.objects.get(pk=pk)
    if request.is_ajax():
        status = request.POST.get('status')
        today = timezone.now()
        old_date = obj.date
        time_diference = (old_date - today)

        if status == 'active':
            if time_diference <= one_day and time_diference >= -two_days: #can't delete task 24h before and 24h later, -2 has to be privatebooking_view -2
                return JsonResponse({ 
                    'msg':'Cannot delete this booking, less than 24h'
                    })
            else:
                obj.delete()
                return JsonResponse({})

        elif status == 'finished':
            return JsonResponse({
                    'msg':'This booking is finished.'
                    })

@login_required
@allowed_users(allowed_roles=['student'])
@privacy_policies_required()
def create_privatebooking(request):
    if request.is_ajax():
        user_id = request.POST.get('user_id')
        student_obj = Student.objects.get(user_id=user_id)
        private_pack_id = request.POST.get('private_pack_id')
        lesson = request.POST.get('lesson')
        teacher_user_id = request.POST.get('teacher_user_id')
        teacher_obj = Teacher.objects.get(user_id=teacher_user_id)        
        date_obj = request.POST.get('date')
        # timezone1 = pytz.timezone(str(student_obj.timezone))
        # print(timezone1.localize(datetime(2015, 3, 8, 3, 0)))
        # # melb = pytz.timezone()
        new_date = parse_datetime(date_obj)
        teacher_task = PrivateBooking.objects.filter(teacher=teacher_obj, date=new_date)
        student_task = PrivateBooking.objects.filter(student=student_obj, date=new_date)
        # private_pack_obj = PrivatePack.objects.get(id=private_pack_id)
        private_pack_obj = PrivatePackPurchased.objects.get(id=private_pack_id)
        # new_date_aware = timezone.make_aware(parse_datetime(date_obj), timezone=pytz.timezone(settings.TIME_ZONE))
        # teacher_task = PrivateBooking.objects.filter(teacher=teacher_obj, date=new_date_aware)
        # student_task = PrivateBooking.objects.filter(student=student_obj, date=new_date_aware)
        if teacher_task:
            return JsonResponse({'created': False, 'message': 'exists'}, safe=False)
        elif student_task:
            return JsonResponse({'created': False, 'message': 'duplicated private booking'}, safe=False)
        new_date_aware = timezone.make_aware(parse_datetime(date_obj), timezone.get_default_timezone())
        PrivateBooking.objects.create(student=student_obj, teacher=teacher_obj, date=new_date_aware, private_pack=private_pack_obj, number_of_lesson=lesson)
        # PrivateBooking.objects.create(student=student_obj, teacher=teacher_obj, date=new_date)
        return JsonResponse({'created': True}) 
    return JsonResponse({'created': False}, safe=False)

@login_required
@allowed_users(allowed_roles=['student', 'teacher'])
@privacy_policies_required()
def get_current_time(request):
    time_data = timezone.now()
    current_time = []
    current_time.append({
        "date_time": time_data.strftime('%Y%m%d%H'),
        # "date": time_data.strftime('%Y/%m/%d'),
        # "time": time_data.strftime('%H:%M:%S'),
        # "time2": timezone.now().strftime('%H:%M:%S')
        })
    return JsonResponse({'current_time': current_time})

@login_required
@allowed_users(allowed_roles=['teacher'])
@privacy_policies_required()
def privatebooking_link(request, pk):
    obj = PrivateBooking.objects.get(pk=pk)    
    if request.is_ajax():
        link = request.POST.get('link')
        status = request.POST.get('status')
        today = timezone.now()
        old_date = obj.date
        time_diference = (old_date - today)

        if time_diference >= -one_day and time_diference <-one_hour: 
            if status == "finished":
                obj.status = "finished"
                obj.save()

                # finish the purchased pack
                pack_purchased = obj.private_pack
                private_bookings = PrivateBooking.objects.filter(student__user_id=obj.student.id, private_pack__id=pack_purchased.id)

                status_private = []
                for p in private_bookings:
                    if p.status == 'active':
                        item = {
                            'id': p.private_pack.id,
                            'status': 'active',
                        }
                    else:
                        item = {
                            'id': p.private_pack.id,
                            'status': 'finished',
                        }
                    status_private.append(item)

                id = pack_purchased.id
                number_of_lessons = int(pack_purchased.pack.number_of_lessons)
                active = status_private.count({'id':pack_purchased.id, 'status':'active'})
                finished = status_private.count({'id':pack_purchased.id, 'status':'finished'})
                pending = number_of_lessons - (active + finished)
                data = []
                data.append({
                    'id': id,
                    'pack_name': str(pack_purchased.pack.name),
                    'level': str(pack_purchased.pack.level),
                    'number_of_lessons': number_of_lessons,
                    'active': active,
                    'finished': finished,
                    'pending': pending,
                })
                if finished == number_of_lessons:
                    obj.private_pack.status = "finished"
                    obj.private_pack.save()

            else:
                return JsonResponse({
                    'msg':"Finish this booking, please check finished"
                    })
        else:
            if time_diference < -one_day:
                obj.delete()
                return JsonResponse({
                    'msg':'Booking expired'
                    })
            else:
                if status == "finished":
                    return JsonResponse({
                        'msg':"Cannot finish this booking, you're still on time"
                        })
                elif link:
                    obj.lesson_link = link
                    obj.save()

                return JsonResponse({})

        # elif time_diference < -one_day:
        #     obj.delete()
        #     return JsonResponse({
        #         'msg':'expired'
        #         })
        # else:
        #     obj.lesson_link = link
        #     obj.save()
    return JsonResponse({})

# #############  group lesson    ################
@login_required
@allowed_users(allowed_roles=['student', 'teacher'])
@privacy_policies_required()
def groupbooking_ongoing_view(request):
    role = request.user.get_role()
    user_id = request.user.id
    if role == 'student':        
        groupbooking_qs = GroupBooking.objects.filter(students__user_id=user_id, status='ongoing')
        context = {
            'groupbooking':groupbooking_qs,
        }
        return render(request, 'schedules/student-groupbooking-ongoing.html', context)
    elif role == 'teacher':
        groupbooking_qs = GroupBooking.objects.filter(teacher__user_id=user_id, status='ongoing')
        context = {
            'groupbooking':groupbooking_qs,
        }
        return render(request, 'schedules/teacher-groupbooking-ongoing.html', context)


@login_required
@allowed_users(allowed_roles=['student', 'teacher'])
@privacy_policies_required()
def groupbooking_open_view(request):
    role = request.user.get_role()
    user_id = request.user.id
    if role == 'student':        
        groupbooking_qs = GroupBooking.objects.filter(students__user_id=user_id, status='open')
        context = {
            'groupbooking':groupbooking_qs,
        }
        return render(request, 'schedules/student-groupbooking-open.html', context)
    elif role == 'teacher':
        groupbooking_qs = GroupBooking.objects.filter(teacher__user_id=user_id, status='open')
        context = {
            'groupbooking':groupbooking_qs,
        }
        return render(request, 'schedules/teacher-groupbooking-open.html', context)


@login_required
@allowed_users(allowed_roles=['student', 'teacher'])
@privacy_policies_required()
def groupbooking_finished_view(request):
    role = request.user.get_role()
    user_id = request.user.id
    if role == 'student':        
        groupbooking_qs = GroupBooking.objects.filter(students__user_id=user_id, status='finished')
        context = {
            'groupbooking':groupbooking_qs,
        }
        return render(request, 'schedules/student-groupbooking-finished.html', context)
    elif role == 'teacher':
        groupbooking_qs = GroupBooking.objects.filter(teacher__user_id=user_id, status='finished')
        context = {
            'groupbooking':groupbooking_qs,
        }
        return render(request, 'schedules/teacher-groupbooking-finished.html', context)


@login_required
@allowed_users(allowed_roles=['teacher'])
@privacy_policies_required()
def update_groupbooking(request, pk):
    groupbooking_obj = GroupBooking.objects.get(pk=pk)
    if request.is_ajax():
        status = request.POST.get('status')
        student_attendance = json.loads(request.POST.get('studentAttendance'))
        link = request.POST.get('link')
        current_date = request.POST.get('date')
        current_date_aware = timezone.make_aware(parse_datetime(current_date), timezone.get_default_timezone())
        # new_date = request.POST.get('date')
            # new_date_aware = timezone.make_aware(parse_datetime(new_date), timezone.get_default_timezone())

        if groupbooking_obj.status == 'ongoing':
            today = timezone.now()
            old_date = current_date_aware
            time_diference = (old_date - today)

            if time_diference >= -one_day and time_diference <-one_hour: 
                if str(student_attendance["finished"]) == "True":
                    group_attendance = GroupAttendance.objects.filter(groupbooking=groupbooking_obj, teacher=groupbooking_obj.teacher, date=current_date_aware)
                    if group_attendance:
                        return JsonResponse({'created': False, 'msg': 'duplicated group attendance'}, safe=False)
                    # add attendace students at the lesson
                    new_groupattendance = GroupAttendance.objects.create(groupbooking=groupbooking_obj, teacher=groupbooking_obj.teacher, date=current_date_aware)
                    students = groupbooking_obj.students.filter(id__in=student_attendance["studentList"])
                    new_groupattendance.students.add(*students)
                    # for student_id in student_attendance["studentList"]:
                    #     student = groupbooking_obj.students.get(id=student_id)

                    # finish the lesson
                    # groupbooking_obj.status = "finished"
                    # groupbooking_obj.save()
                else:
                    return JsonResponse({
                        'msg':"Cannot update this booking, click the finished button"
                        })

            else:
                if time_diference < -one_day:
                    groupbooking_obj.delete()
                    return JsonResponse({
                        'msg':'Booking expired'
                        })
                else:
                    if str(student_attendance["finished"]) == "True":
                        return JsonResponse({
                            'msg':"Cannot finish this booking, you're still on time"
                            })                    
                    elif link:
                        groupbooking_obj.lesson_link = link
                        groupbooking_obj.save()

                    return JsonResponse({
                        'teacher': groupbooking_obj.teacher.full_name(),
                        'date': current_date_aware
                        })
        else:
            return JsonResponse({
                'msg':'This booking is finished'
            })


# #############  group lesson    ################