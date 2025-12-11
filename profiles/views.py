from django.contrib.auth.decorators import login_required
from schedules.decorators import allowed_users, privacy_policies_required
from django.shortcuts import render
from .models import Student, Teacher, StudentPrivacyPolicy, TeacherPrivacyPolicy
from .forms import TeacherUploadForm, StudentUploadForm, UserProfileUpdateForm, EmailForm
from schedules.models import PrivatePackPurchased, PrivateBooking, GroupBooking
from lessons.models import PrivatePack
from django.contrib.auth import get_user_model
from django.views.generic.edit import UpdateView
from django.urls import reverse_lazy
from django import forms
# Create your views here.


from django.contrib.auth.tokens import PasswordResetTokenGenerator

User = get_user_model()


from django.shortcuts import render, redirect
from django.utils.http import urlsafe_base64_decode



@login_required
@allowed_users(allowed_roles=['student', 'teacher'])
def privacy_policy_view(request):
    role = ''
    privacy_policy = ''
    if request.user.role:
        role = request.user.role
    
        if role == 'student':
            privacy_policy = StudentPrivacyPolicy.objects.all()

        else:
            privacy_policy = TeacherPrivacyPolicy.objects.all()

    context = {
        'privacy_policy': privacy_policy
    }
    return render(request, 'profiles/privacy-policy.html', context)


@login_required
@allowed_users(allowed_roles=['student', 'teacher']) 
def privacy_policy_accept(request):
    if request.method == 'POST':
        role = request.user.role
        if role:
            try:
                userprofile = User.objects.get(id=request.user.id)
                if role == 'student': # student
                    userprofile.student.privacy_policy = True
                    userprofile.student.save()
                else:                   #teacher
                    userprofile.teacher.privacy_policy = True
                    userprofile.teacher.save()
            except:
                pass
    return redirect('profiles:profile')


@login_required
@allowed_users(allowed_roles=['student', 'teacher'])
@privacy_policies_required()
def profile_view(request):
    profile = User.objects.get(id=request.user.id)
    if profile.role == 'student':
        qs_profile = Student.objects.get(user_id=request.user.id)
        purchased_packs = PrivatePackPurchased.objects.filter(student__user_id=request.user.id)
        task_amount = PrivateBooking.objects.filter(student__user_id=request.user.id).count()
        group_pack_numbers = GroupBooking.objects.filter(students=request.user.id).count()
        
        context = {
            'qs_profile': qs_profile,
            'qs_packs': purchased_packs,
            'task_amount': task_amount,
            'group_pack_numbers': group_pack_numbers,
        }
        return render(request, 'profiles/student-profile.html', context)
    elif profile.role == 'teacher':
        level = Teacher.objects.get(user_id=request.user.id).level
        qs_packs = PrivatePack.objects.filter(level=level)
        qs_profile = Teacher.objects.get(user_id=request.user.id)
        task_amount = PrivateBooking.objects.filter(teacher__user_id=request.user.id).count()
        group_packs = GroupBooking.objects.filter(teacher=request.user.id)
        group_pack_numbers = group_packs.count()
        
        context = {
            'qs_profile': qs_profile,
            'qs_packs': qs_packs,
            'level': level,
            'task_amount': task_amount,
            'group_pack_numbers': group_pack_numbers,
            # 'group_packs': group_packs,
        }
        return render(request, 'profiles/teacher-profile.html', context)

@login_required
@allowed_users(allowed_roles=['student', 'teacher'])
@privacy_policies_required()
def edit_view(request):
    profile = User.objects.get(id=request.user.id)
    userForm = UserProfileUpdateForm(instance=profile)
    if profile.role == 'student':
        qs_profile = Student.objects.get(user_id=request.user.id)
        form = StudentUploadForm(instance=qs_profile)
    elif profile.role == 'teacher':
        qs_profile = Teacher.objects.get(user_id=request.user.id)
        form = TeacherUploadForm(instance=qs_profile)

    if request.method == 'POST':
        if profile.role == 'student':
            form = StudentUploadForm(request.POST, request.FILES, instance=qs_profile)
        elif profile.role == 'teacher':
            form = TeacherUploadForm(request.POST, request.FILES, instance=qs_profile)
        userForm = UserProfileUpdateForm(request.POST or None, instance=profile)
        # https://stackoverflow.com/questions/32942529/django-not-null-constraint-failed-userprofile-user-id-in-case-of-uploading-a-fil
        if all([form.is_valid(), userForm.is_valid()]):
            form.save()
            userForm.save()
            return redirect('profiles:profile')

    context = {
        'qs_profile': qs_profile,
        'form':form,
        'user_form' : userForm,
    }
    return render(request, 'profiles/edit.html', context)


class EmailUpdate(UpdateView):
    form_class = EmailForm
    success_url = reverse_lazy('profiles:profile')
    template_name = 'profiles/profile-email-form.html'

    def get_object(self):
        return self.request.user

    def get_form(self, form_class=None):
        form = super(EmailUpdate, self).get_form()
        # Modificar en tiempo real
        form.fields['email'].widget = forms.EmailInput(
            attrs={'class':'form-control mb-2', 'placeholder':'Email'})
        return form

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs() 
        kwargs.update({'request': self.request})
        return kwargs


def activate_view(request,uidb64,token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        myuser = User.objects.get(id=uid)
    except (TypeError,ValueError,OverflowError,User.DoesNotExist):
        myuser = None

    token_maker = PasswordResetTokenGenerator()
    
    if myuser is not None and token_maker.check_token(myuser,token):

        if myuser.role:
            if myuser.role == 'student':
                user_profile = Student.objects.get(user_id=myuser.id)
            elif myuser.role == 'teacher':
                user_profile = Teacher.objects.get(user_id=myuser.id)

            user_profile.email_confirmed = True
            user_profile.save()

            new_password_token = token_maker.make_token(myuser)
            return redirect('accounts:password-reset-confirm-view', uidb64, new_password_token)
        return render(request,'profiles/activation_failed.html')
    else:
        return render(request,'profiles/activation_failed.html')