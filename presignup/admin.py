from django.contrib import admin
from .models import Presignup
from .forms import PresignupForm

# Register your models here.
from django import forms
from lessons.models import PrivatePack

class PrivatePackChoiceField(forms.ModelChoiceField) :
    def label_from_instance(self, obj) :
        return "{} - {} USD".format(obj.name, obj.price)

class PresignupAdmin(admin.ModelAdmin):
    form = PresignupForm
    list_display = ('email', 'credit_quantity', 'curr', 'created', 'updated')
    search_fields = ['email']
    list_filter = ['credit_quantity']
    # readonly_fields = ['curr']
    exclude = ('curr',)
    # readonly_fields = ['curr']

    def formfield_for_foreignkey( self, db_field, request, **kwargs):
        if db_field.name == "private_pack":
            kwargs["queryset"] = PrivatePack.objects.all()
            return PrivatePackChoiceField(queryset=PrivatePack.objects.all())
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

admin.site.register(Presignup, PresignupAdmin)



