from django.contrib import admin
from .models import Teacher, Student, StudentPrivacyPolicy, TeacherPrivacyPolicy

from import_export import fields, resources
from import_export.admin import ExportActionMixin

# # Register your models here.

# MAX_OBJECTS = 1

# class PrivacyPolicyAdmin(admin.ModelAdmin):
#     def has_add_permission(self, request):
#         if self.model.objects.count() >= MAX_OBJECTS:
#             return False
#         return super().has_add_permission(request)

class TeacherResource(resources.ModelResource):
    full_name = fields.Field()

    class Meta:
        model = Teacher
        fields = ['user__id', 'full_name', 'user__email', 'email_confirmed', 'level', 'timezone']
        export_order = ['user__id', 'full_name', 'user__email', 'email_confirmed', 'level', 'timezone']

    def dehydrate_full_name(self, Teacher): 
        return f'{Teacher.user.first_name} {Teacher.user.last_name}'


class TeacherAdmin(ExportActionMixin, admin.ModelAdmin):
    resource_class = TeacherResource
    actions = None
    readonly_fields = ['user', 'full_name', 'user_email']
    list_display = ['user_id', 'full_name', 'user_email', 'email_confirmed', 'level', 'timezone']
    search_fields = ['user__id', 'user__email', 'user__first_name', 'user__last_name']
    list_filter = ['level', 'email_confirmed']
    fieldsets = (
        (None, {
            'fields': ('user', 'full_name', 'user_email', 'email_confirmed', 'level', 'avatar', 'timezone', 'phone_number')
        }),
        ('weekly class schedule', {'fields': (('sunday', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday'),)}),
    )
    
    ordering = ['user_id']
    
    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        if '/admin/accounts/user/' in request.path:
            return True
        return False

    @admin.display(ordering='user__first_name')
    def full_name(self, obj):
        return obj.user.full_name()

    @admin.display(description='email')
    def user_email(self, obj):
        return obj.user.email


class StudentResource(resources.ModelResource):
    full_name = fields.Field()

    class Meta:
        model = Student
        fields = ['user__id', 'full_name', 'user__email', 'balance', 'email_confirmed', 'level', 'timezone', 'date_of_birth']
        export_order = ['user__id', 'full_name', 'user__email', 'balance', 'email_confirmed', 'level', 'timezone', 'date_of_birth']

    def dehydrate_full_name(self, Student): 
        return f'{Student.user.first_name} {Student.user.last_name}'


class StudentAdmin(ExportActionMixin, admin.ModelAdmin):
    resource_class = StudentResource
    actions = None
    readonly_fields = ['user', 'full_name', 'email']
    list_display = ['user_id', 'full_name', 'email', 'email_confirmed', 'privacy_policy', 'level', 'balance', 'timezone']
    search_fields = ['user__id', 'user__email', 'user__first_name', 'user__last_name']
    list_filter = ['email_confirmed', 'privacy_policy', 'level']
    ordering = ['user_id']
    fieldsets = ( 
        (None, {
            'fields': ('user', 'full_name', 'email', 'email_confirmed', 'privacy_policy', 'level' ,'avatar', 'balance', 'timezone', 'date_of_birth', 'active_date_of_birth', 'phone_number')
        }),
        ('address', {'fields': ('address', 'postal_code', 'city', 'active_address')}),
        ('debt', {'fields': ('pending_debt', 'debt_message')}),
    )


    def has_add_permission(self, request): 
        return False

    def has_delete_permission(self, request, obj=None):
        if '/admin/accounts/user/' in request.path:
            return True
        return False

    @admin.display(ordering='user__first_name')
    def full_name(self, obj):
        return obj.user.full_name() 

    @admin.display(description='email')
    def email(self, obj):
        return obj.user.email


class StudentPrivacyPolicyAdmin(admin.ModelAdmin):
    class Media:
        css = {
            'all': ('profiles/css/custom_ckeditor.css',)
        }

class TeacherPrivacyPolicyAdmin(admin.ModelAdmin):
    class Media:
        css = {
            'all': ('profiles/css/custom_ckeditor.css',)
        }


admin.site.register(Teacher, TeacherAdmin)
admin.site.register(Student, StudentAdmin)
admin.site.register(StudentPrivacyPolicy, StudentPrivacyPolicyAdmin)
admin.site.register(TeacherPrivacyPolicy, TeacherPrivacyPolicyAdmin)
