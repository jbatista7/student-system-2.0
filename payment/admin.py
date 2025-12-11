from django.contrib import admin

from import_export import fields, resources
from import_export.admin import ExportActionMixin

from .models import CreditPayment, PresignupPayment, UnapprovedTransaction, PendingPresignupPayment, PendingCreditPayment, DebtPayment, PendingDebtPayment
from presignup.models import Presignup

from django.http import HttpResponseRedirect

from django.contrib.auth import get_user_model

from profiles.models import Student
from schedules.models import PrivatePackPurchased
from shop.models import CreditPrice


User = get_user_model()

# Register your models here.


class CreditPaymentResource(resources.ModelResource):
    full_name = fields.Field()

    class Meta:
        model = CreditPayment
        fields = ('processingDate', 'referenceCode', 'transactionId', 'price', 'student', 'student__user__email', 'full_name','credit_quantity')
        export_order = ('processingDate', 'referenceCode', 'transactionId', 'student', 'student__user__email', 'full_name', 'price', 'credit_quantity')

    def dehydrate_full_name(self, CreditPayment):
        return f'{CreditPayment.student.user.first_name} {CreditPayment.student.user.last_name}'


class CreditPaymentAdmin(ExportActionMixin, admin.ModelAdmin):
    resource_class = CreditPaymentResource
    list_display = ['student', 'credit_quantity', 'price', 'processingDate']
    readonly_fields = ['curr', 'created', 'updated']
    search_fields = ['student_id', 'student__user__first_name', 'student__user__last_name', 'student__user__email']


class PresignupPaymentResource(resources.ModelResource):
    full_name = fields.Field()

    class Meta:
        model = PresignupPayment
        fields = ('processingDate', 'referenceCode', 'transactionId', 'price', 'student', 'student__user__email', 'full_name','credit_quantity')
        export_order = ('processingDate', 'referenceCode', 'transactionId', 'student', 'student__user__email', 'full_name', 'price', 'credit_quantity')

    def dehydrate_full_name(self, PresignupPayment):
        return f'{PresignupPayment.student.user.first_name} {PresignupPayment.student.user.last_name}'


class PresignupPaymentAdmin(ExportActionMixin, admin.ModelAdmin):
    resource_class = PresignupPaymentResource
    list_display = ['student', 'credit_quantity', 'price', 'processingDate']
    readonly_fields = ['curr', 'created', 'updated']
    search_fields = ['student_id', 'student__user__first_name', 'student__user__last_name', 'student__user__email']

class PendingPresignupPaymentResource(resources.ModelResource):
    full_name = fields.Field()

    class Meta:
        model = PendingPresignupPayment
        fields = ('processingDate', 'referenceCode', 'transactionId', 'price', 'email','credit_quantity')
        export_order = ('processingDate', 'referenceCode', 'transactionId', 'email', 'price', 'credit_quantity')

    def dehydrate_full_name(self, PendingPresignupPayment):
        return f'{PendingPresignupPayment.first_name} {PendingPresignupPayment.last_name}'


class PendingPresignupPaymentAdmin(ExportActionMixin, admin.ModelAdmin):
    resource_class = PendingPresignupPaymentResource
    list_display = ['email', 'credit_quantity', 'price', 'processingDate']
    readonly_fields = ['curr', 'created', 'updated']
    search_fields = ['email']

    change_form_template = "payment/pending_changeform.html"

    def response_change(self, request, obj):
        if "_approve-transaction" in request.POST:
            try:
                # register pending presignup
                presignup = Presignup.objects.get(email=obj.email)
                pending_presignup = PendingPresignupPayment.objects.get(email=obj.email)
                password = User.objects.make_random_password() # generate any pass for create the user
                new_user = User.objects.create_user(email=obj.email, role='student', first_name=pending_presignup.first_name, last_name=pending_presignup.last_name)
                new_user.set_password(password)
                # new_user.save()

                # save presignup payments
                st = Student.objects.get(user__email=obj.email)
                st.level = presignup.level
                st.balance = st.balance + obj.credit_quantity
                st.save()    

                PresignupPayment.objects.create(
                    student=st,
                    first_name = pending_presignup.first_name,
                    last_name = pending_presignup.last_name,
                    credit_quantity=obj.credit_quantity,  
                    referenceCode=obj.referenceCode,
                    transactionState="4-APPROVED",
                    transactionId=obj.transactionId,
                    processingDate=obj.processingDate,
                    price=obj.price
                    )

                # delete pending presignup 
                obj.delete()
                presignup.delete()
                self.message_user(request, "This transaction is now approved")
            except:
                pass
            return HttpResponseRedirect("/admin/payment/pendingpresignuppayment/")
        return super().response_change(request, obj)
        #     print('self')
            # print(obj.email)
            # matching_names_except_this = self.get_queryset( request).filter(name=obj.name).exclude(pk=obj.id)
            # matching_names_except_this.delete()
            # obj.is_unique = True


class PendingCreditPaymentResource(resources.ModelResource):
    full_name = fields.Field()

    class Meta:
        model = PendingCreditPayment
        fields = ('processingDate', 'referenceCode', 'transactionId', 'price', 'student', 'student__user__email', 'full_name','credit_quantity')
        export_order = ('processingDate', 'referenceCode', 'transactionId', 'student', 'student__user__email', 'full_name', 'price', 'credit_quantity')

    def dehydrate_full_name(self, PendingCreditPayment):
        return f'{PendingCreditPayment.student.user.first_name} {PendingCreditPayment.student.user.last_name}'


class PendingCreditPaymentAdmin(ExportActionMixin, admin.ModelAdmin):
    resource_class = PendingCreditPaymentResource
    list_display = ['student', 'price', 'processingDate']
    readonly_fields = ['curr', 'created', 'updated']
    # list_filter = ['private_pack']
    search_fields = ['student']

    change_form_template = "payment/pending_changeform.html"

    def response_change(self, request, obj):
        if "_approve-transaction" in request.POST:
            try:

                CreditPayment.objects.create(
                    referenceCode=obj.referenceCode,
                    transactionState=obj.transactionState,
                    transactionId=obj.transactionId,
                    processingDate=obj.processingDate,
                    price=obj.price,
                    student=obj.student,
                    credit_quantity=obj.credit_quantity
                    )
                obj.student.balance = obj.student.balance + obj.credit_quantity
                obj.student.save()

                # delete pending credit 
                obj.delete()
                self.message_user(request, "This transaction is now approved")
            except:
                pass
            return HttpResponseRedirect("/admin/payment/pendingcreditpayment/")
        return super().response_change(request, obj)
        #     print('self')
            # print(obj.email)
            # matching_names_except_this = self.get_queryset( request).filter(name=obj.name).exclude(pk=obj.id)
            # matching_names_except_this.delete()
            # obj.is_unique = True


class UnapprovedTransactionResource(resources.ModelResource):
    class Meta:
        model = UnapprovedTransaction
        fields = ('processingDate', 'referenceCode', 'transactionId', 'price', 'email', 'created', 'updated')
        export_order = ('processingDate', 'referenceCode', 'transactionId', 'price', 'email', 'created', 'updated')


class UnapprovedTransactionAdmin(ExportActionMixin, admin.ModelAdmin): 
    resource_class = UnapprovedTransactionResource
    list_display = ['email', 'price', 'processingDate']
    readonly_fields = ['curr', 'created', 'updated']
    # list_filter = ['private_pack']
    search_fields = ['email']




class DebtPaymentResource(resources.ModelResource):
    full_name = fields.Field()

    class Meta:
        model = DebtPayment
        fields = ('processingDate', 'referenceCode', 'transactionId', 'price', 'student', 'student__user__email', 'full_name')
        export_order = ('processingDate', 'referenceCode', 'transactionId', 'student', 'student__user__email', 'full_name', 'price')

    def dehydrate_full_name(self, CreditPayment):
        return f'{CreditPayment.student.user.first_name} {CreditPayment.student.user.last_name}'


class DebtPaymentAdmin(ExportActionMixin, admin.ModelAdmin):
    resource_class = DebtPaymentResource
    list_display = ['student', 'price', 'processingDate']
    readonly_fields = ['curr', 'created', 'updated']
    search_fields = ['student_id', 'student__user__first_name', 'student__user__last_name', 'student__user__email']


class PendingDebtPaymentResource(resources.ModelResource):
    full_name = fields.Field()

    class Meta:
        model = PendingDebtPayment
        fields = ('processingDate', 'referenceCode', 'transactionId', 'price', 'student', 'student__user__email', 'full_name')
        export_order = ('processingDate', 'referenceCode', 'transactionId', 'student', 'student__user__email', 'full_name', 'price')

    def dehydrate_full_name(self, CreditPayment):
        return f'{CreditPayment.student.user.first_name} {CreditPayment.student.user.last_name}'


class PendingDebtPaymentAdmin(ExportActionMixin, admin.ModelAdmin):
    resource_class = PendingDebtPaymentResource
    list_display = ['student', 'price', 'processingDate']
    readonly_fields = ['curr', 'created', 'updated']
    # list_filter = ['private_pack']
    search_fields = ['student']

    change_form_template = "payment/pending_changeform.html"

    def response_change(self, request, obj):
        if "_approve-transaction" in request.POST:
            try:
                obj.student.user.is_active = True
                obj.student.pending_debt = 0
                obj.student.debt_message = ''
                obj.student.user.save()
                obj.student.save()

                # delete pending credit 
                obj.delete()
                self.message_user(request, "This debt is paid")
            except:
                pass
            return HttpResponseRedirect("/admin/payment/pendingcreditpayment/")
        return super().response_change(request, obj)
        #     print('self')
            # print(obj.email)
            # matching_names_except_this = self.get_queryset( request).filter(name=obj.name).exclude(pk=obj.id)
            # matching_names_except_this.delete()
            # obj.is_unique = True


admin.site.register(CreditPayment, CreditPaymentAdmin)
admin.site.register(PresignupPayment, PresignupPaymentAdmin)
admin.site.register(PendingPresignupPayment, PendingPresignupPaymentAdmin) 
admin.site.register(PendingCreditPayment, PendingCreditPaymentAdmin) 
admin.site.register(UnapprovedTransaction, UnapprovedTransactionAdmin)
admin.site.register(DebtPayment, DebtPaymentAdmin)
admin.site.register(PendingDebtPayment, PendingDebtPaymentAdmin)