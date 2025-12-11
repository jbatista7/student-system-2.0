from django.contrib import admin
from .models import CreditPrice, CreditPromotion

# Register your models here.

MAX_OBJECTS = 1

class CreditPriceAdmin(admin.ModelAdmin):

    def has_add_permission(self, request):
        if self.model.objects.count() >= MAX_OBJECTS:
            return False
        return super().has_add_permission(request)
   

admin.site.register(CreditPrice, CreditPriceAdmin)
admin.site.register(CreditPromotion)