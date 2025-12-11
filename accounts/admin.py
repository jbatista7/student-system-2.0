from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .forms import UserAdminCreationForm, UserAdminChangeForm
from django import forms
from django.contrib.auth.forms import ReadOnlyPasswordHashField

from import_export import fields, resources
from import_export.admin import ExportActionMixin


User = get_user_model()

class UserAdminChangeForm(forms.ModelForm):
    # if User.is_superuser:
    password = ReadOnlyPasswordHashField(label=("Password"),
        help_text= ("Raw passwords are not stored, so there is no way to see "
                    "this user's password, but you can change the password "
                    "using <a href=\"./../password/\">this form</a>."))



class UserAdminResource(resources.ModelResource):
    # full_name = fields.Field()
    # "id": 24016, "password": "pbkdf2_sha256$260000$D1r7pTmmcTdv9YRppkk84A$osAYW8JNclNA3vU5cbWQLK4aRgLHgfOKZrwWLtxD5Is=", "last_login": "2023-01-16 10:54:52", "groups": "", "user_permissions": "", "email": "sge1@gmail.com", "first_name": "Juan", "last_name": "Valencia", "role": "student", "is_active": "1", "staff": "0", "superuser": "0", "admin": "0", "created": "2022-12-12 10:49:40", "updated": "2023-01-06 15:32:14"}

    class Meta:
        model = User
        fields = ('id', 'role', 'email', 'last_login', 'is_active', 'created', 'updated')
        export_order = ('id', 'role', 'email', 'last_login', 'is_active', 'created', 'updated')

    # def dehydrate_full_name(self, CreditPayment):
    #     return f'{CreditPayment.student.user.first_name} {CreditPayment.student.user.last_name}'


class UserAdmin(ExportActionMixin, BaseUserAdmin):
    # The forms to add and change user instances
    resource_class = UserAdminResource
    form = UserAdminChangeForm
    add_form = UserAdminCreationForm

    # The fields to be used in displaying the User model.
    # These override the definitions on the base UserAdmin
    # that reference specific fields on auth.User.
    list_display = ['id', 'full_name', 'email', 'role', 'get_groups', 'staff', 'created', 'updated']
    list_filter = ['staff', 'role', 'groups']
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name')}),
        ('Permissions', {'fields': ('is_active','staff', 'groups')}),
    )
    # add_fieldsets is not a standard ModelAdmin attribute. UserAdmin
    # overrides get_fieldsets to use this attribute when creating a user.
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'password', 'password_2', 'role')}
        ),
    )
    search_fields = ['id', 'first_name', 'last_name', 'email']
    ordering = ['email']
    filter_horizontal = ('groups',)

    def get_groups(self, obj):
        return list(obj.groups.values_list('name',flat=True))

    get_groups.short_description = 'Groups'

    def get_readonly_fields( self, request, obj=None):
        try:
            if not request.user.is_superuser:
                if obj.is_superuser:
                    return ["staff","groups", "admin", "superuser", "email", "first_name", "last_name", "password", "active"]
                return ["staff","groups", "admin", "superuser", "active"]
            elif not obj.is_superuser and request.user.is_superuser:
                return []
            else:
                return ["staff","groups", "admin", "superuser", "active"]
        except:
            return ["staff","groups", "admin", "superuser", "active"]


admin.site.register(User, UserAdmin)    