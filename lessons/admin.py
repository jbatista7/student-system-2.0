from django.contrib import admin
from .models import PrivatePack, SupportAndSales, Magazines, PrivateLevel, GroupPack

from import_export import fields, resources
from import_export.admin import ExportActionMixin

# Register your models here.

class PrivatePackResource(resources.ModelResource):

    class Meta:
        model = PrivatePack
        fields = ('name', 'level', 'number_of_lessons', 'pack_credits','created', 'updated')
        export_order = ('name', 'level', 'number_of_lessons', 'pack_credits','created', 'updated')


class PrivatePackAdmin(ExportActionMixin, admin.ModelAdmin):
    resource_class = PrivatePackResource
    list_filter = ['level']
    fields = ['name', 'image', 'description', 'level', 'number_of_lessons', 'pack_credits']
    list_display = ['name', 'number_of_lessons', 'level', 'pack_credits', 'created']

    @admin.display(ordering='name')
    def number_of_lessons(self, obj):
        return obj.lessons.count()


class GroupPackResource(resources.ModelResource):

    class Meta:
        model = GroupPack
        fields = ('name', 'number_of_students', 'created', 'updated')
        export_order = ('name', 'number_of_students', 'created', 'updated')


class GroupPackAdmin(ExportActionMixin, admin.ModelAdmin):
    resource_class = GroupPackResource
    list_display = ['name', 'number_of_students', 'created']


MAX_OBJECTS = 5

class SupportAndSalesAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        if self.model.objects.count() >= MAX_OBJECTS:
            return False
        return super().has_add_permission(request)

class MagazineAdmin(admin.ModelAdmin):
     def has_add_permission(self, request):
        if self.model.objects.count() >= MAX_OBJECTS:
            return False
        return super().has_add_permission(request)

admin.site.register(PrivateLevel)
admin.site.register(PrivatePack, PrivatePackAdmin)
admin.site.register(SupportAndSales, SupportAndSalesAdmin)
admin.site.register(Magazines)
admin.site.register(GroupPack, GroupPackAdmin)

