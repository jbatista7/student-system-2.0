from django.urls import path
from .views import (
    privatebooking_active_view, 
    privatebooking_finished_view, 
    get_privatepackpurchased_data, 
    get_privatepack_lessons_data, 
    get_privatepack_teachers_data, 
    create_privatebooking,
    get_student_privatebooking_data,
    get_individual_privatebooking,
    update_privatebooking,
    privatebooking_link,
    delete_privatebooking, 
    get_teacher_privatebooking_data,
    finish_privatebooking,
    get_current_time,
    # group views
    groupbooking_ongoing_view,
    groupbooking_open_view,
    groupbooking_finished_view,
    update_groupbooking,
    
)

app_name = 'schedules'

urlpatterns = [
    path('private-bookings/active/', privatebooking_active_view, name='private-booking-active'),
    path('private-bookings/finished/', privatebooking_finished_view, name='private-booking-finished'),
    path('packs-json/', get_privatepackpurchased_data, name='packs-json'),
    path('lessons-json/<str:pack>/', get_privatepack_lessons_data, name='lessons-json'),
    path('teachers-json/<str:level>/', get_privatepack_teachers_data, name='teachers-json'), 
    path('create-privatebooking/', create_privatebooking, name='create-privatebooking'),
    path('task-data/', get_student_privatebooking_data, name='task-data'),
    path('get-task/<int:task>/', get_individual_privatebooking, name='get-task'),
    path('<pk>/update/', update_privatebooking, name='task-update'),
    path('<pk>/link/', privatebooking_link, name='task-link'),
    path('<pk>/finish/', finish_privatebooking, name='task-finish'),
    path('<pk>/delete/', delete_privatebooking, name='task-delete'),
    path('teacher-task/', get_teacher_privatebooking_data, name='teacher-task'),
    path('get-current-time/', get_current_time, name='get-current-time'),
    path('group-bookings/ongoing/', groupbooking_ongoing_view, name='group-booking-ongoing'),
    path('group-bookings/open/', groupbooking_open_view, name='group-booking-open'),
    path('group-bookings/finished/', groupbooking_finished_view, name='group-booking-finished'),
    path('<pk>/group-booking-update/', update_groupbooking, name='group-booking-update'),
] 