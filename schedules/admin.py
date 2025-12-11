from django.contrib import admin
# from dynamic_raw_id.admin import DynamicRawIDMixin
from django import forms
from django.utils.html import format_html_join
from django.utils.safestring import mark_safe
from .models import PrivateBooking, PrivatePackPurchased, GroupBooking, GroupAttendance

from import_export import fields, resources
from import_export.admin import ExportActionMixin

# Register your models here.

class PrivateBookingResource(resources.ModelResource):
    full_name = fields.Field()

    class Meta:
        model = PrivateBooking
        fields = ('teacher', 'status', 'student', 'date')
        export_order = ('teacher' , 'full_name', 'status', 'student', 'date')

    def dehydrate_full_name(self, PrivateBooking):
        return f'{PrivateBooking.teacher.user.first_name} {PrivateBooking.teacher.user.last_name}'


class PrivateBookingAdmin(ExportActionMixin, admin.ModelAdmin):
    resource_class = PrivateBookingResource
    list_display = ['student', 'student_full_name', 'teacher_full_name', 'status', 'date']
    readonly_fields = ['student_full_name', 'created', 'updated']
    list_filter = ['status']
    search_fields = ['student_id', 'student__user__first_name', 'student__user__last_name', 'student__user__email', 'teacher__user__first_name', 'teacher__user__last_name', 'teacher__user__email']
    raw_id_fields = ['student', 'teacher']

    @admin.display(ordering='student', description='Student')
    def student_full_name(self, obj):
        return obj.student.user.full_name()

    @admin.display(ordering='teacher', description='Teacher')
    def teacher_full_name(self, obj):
        return obj.teacher.user.full_name()


class GroupBookingForm(forms.ModelForm):
    #!!!https://stackoverflow.com/questions/20203806/limit-maximum-choices-of-manytomanyfield
    #https://stackoverflow.com/questions/38167275/showing-validation-error-from-m2m-changed-signal-in-django-admin
    def clean_students(self):
        students = self.cleaned_data['students']
        nmb_st = self.cleaned_data['group_pack'].number_of_students
        if len(students) > int(nmb_st):
            raise forms.ValidationError(f'You can add maximum {nmb_st} students')
        return students
    class Meta:
        model = GroupBooking
        fields = '__all__'


class GroupBookingResource(resources.ModelResource):
    number_of_students = fields.Field()

    class Meta:
        model = GroupBooking
        fields = ('group_pack', 'pack_credits', 'teacher', 'number_of_students', 'status', 'created', 'updated')
        export_order = ('group_pack', 'pack_credits', 'teacher', 'number_of_students', 'status', 'created', 'updated')

    # use this to get manytomany field
    def dehydrate_number_of_students(self, GroupBooking):
        return str(GroupBooking.students.count())


class GroupBookingAdmin(ExportActionMixin, admin.ModelAdmin):
    resource_class = GroupBookingResource
    list_display = ['group_pack', 'pack_credits', 'teacher', 'number_of_students', 'status']
    list_filter = ['status']
    form = GroupBookingForm
    raw_id_fields = ['teacher', 'group_pack']
    # dynamic_raw_id_fields = ('students',)
    autocomplete_fields = ["students"]
    # readonly_fields = ["students_display"]

    def students_display(self, instance):
        # assuming get_full_address() returns a list of strings
        # for each line of the address and you want to separate each
        # line by a linebreak
        return format_html_join(
            mark_safe('<br><br>'),
            '{}',
            ((f"{student.id} - {student.user.first_name} {student.user.last_name}",) for student in instance.students.all()),
        ) or mark_safe("<span class='errors'>I can't determine these students.</span>")

    # short_description functions like a model field's verbose_name
    students_display.short_description = "Students"

    # use this to get manytomany field
    def number_of_students(self, obj): 
        return str(obj.students.count())

    # def show_students(self, obj): # You can create a custom method and show it in the 'list_display'
    #     return ", ".join([f"{student.id} - {student.user.first_name} {student.user.last_name}" for student in obj.students.all()])
    # show_students.short_description = "students"


class GroupAttendanceAdmin(ExportActionMixin, admin.ModelAdmin):
    list_display = ['groupbooking', 'teacher', 'date']
    raw_id_fields = ['students', 'teacher', 'groupbooking']


class PrivatePackPurchasedResource(resources.ModelResource):
    full_name = fields.Field()

    class Meta:
        model = PrivatePackPurchased
        fields = ('student', 'pack__name', 'pack__level__name', 'pack__number_of_lessons', 'pack__pack_credits', 'created', 'updated')
        export_order = ('student' , 'full_name', 'pack__name', 'pack__level__name', 'pack__number_of_lessons', 'pack__pack_credits', 'created', 'updated')

    def dehydrate_full_name(self, PrivatePackPurchased):
        return f'{PrivatePackPurchased.student.user.first_name} {PrivatePackPurchased.student.user.last_name}'


class PrivatePackPurchasedAdmin(ExportActionMixin, admin.ModelAdmin):
    resource_class = PrivatePackPurchasedResource
    list_display = ['student_id', 'full_name', 'pack', 'status', 'created', 'updated']
    list_filter = ['pack', 'status']
    readonly_fields = ['full_name']
    fields = ['student', 'pack', 'status', 'pack_credits']
    search_fields = ['student__user__first_name', 'student__user__last_name', 'student__user__email', 'student__user__id']
    raw_id_fields = ['student']

    # def has_change_permission(self, request, obj =None):
    #     return False

    @admin.display(ordering='student')
    def full_name(self, obj):
        return obj.student.user.full_name()

    
admin.site.register(PrivatePackPurchased, PrivatePackPurchasedAdmin)
admin.site.register(PrivateBooking, PrivateBookingAdmin)
admin.site.register(GroupBooking, GroupBookingAdmin)
admin.site.register(GroupAttendance, GroupAttendanceAdmin)