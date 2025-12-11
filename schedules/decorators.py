from django.http import HttpResponse
from django.shortcuts import redirect


def allowed_users(allowed_roles=[]):
    def decorator(view_func):
        def wrapper_func(request, *args, **kwargs):

            role = None
            if request.user.get_role():
                role = request.user.get_role()

            if role in allowed_roles:
                return view_func(request, *args, **kwargs)
            else:
                return HttpResponse('You are not authorized to view this page')
            
        return wrapper_func
    return decorator


def privacy_policies_required():
    def decorator(view_func):
        def wrapper_func(request, *args, **kwargs):
            privacy_policy = None
            role = None
            if request.user.get_role():
                role = request.user.get_role()
            if role == 'student':
                privacy_policy = request.user.student.get_privacy_policy()
            elif role == 'teacher':
                privacy_policy = request.user.teacher.get_privacy_policy()

            if privacy_policy == 'True':
                return view_func(request, *args, **kwargs)
            return redirect('profiles:privacy_policy')
            
        return wrapper_func
    return decorator


def active_required():
    def decorator(view_func):
        def wrapper_func(request, *args, **kwargs):
            privacy_policy = None
            role = None
            if request.user.get_role():
                role = request.user.get_role()
            if role == 'student':
                privacy_policy = request.user.student.get_privacy_policy()
            elif role == 'teacher':
                privacy_policy = request.user.teacher.get_privacy_policy()

            if privacy_policy == 'True':
                return view_func(request, *args, **kwargs)
            return redirect('profiles:privacy_policy')
            
        return wrapper_func
    return decorator
    
# user_passes_testuser_login_required = user_passes_test(lambda user: user.is_active, login_url='/')

# def active_user_required(view_func):
#     decorated_view_func = login_required(user_login_required(view_func))
#     return decorated_view_func

# def is_recruiter(self):
# if str(self.user_type) == 'Recruiter':
#     return True
# else:
#     return False
# rec_login_required = user_passes_test(lambda u: True if u.is_recruiter else False, login_url='/')def recruiter_login_required(view_func):
# decorated_view_func = login_required(rec_login_required(view_func), login_url='/')
# return decorated_view_func@recruiter_login_required
# def index(request):
# return render(request, 'index.html')