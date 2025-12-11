from django.db import models

from profiles.models import Student
from lessons.models import PrivatePack
from django.core.validators import FileExtensionValidator
from .utils import CURRENCY_CHOICES

# Create your models here.
def invoice_file_path(instance, filename):
    return "invoices/{}/{}".format(instance.student.id, filename)

class PaymentAbstract(models.Model):
    curr = models.CharField(max_length=50, choices=CURRENCY_CHOICES, default='USD')
    referenceCode = models.CharField(help_text='payu response', max_length=250)
    transactionState = models.CharField(help_text='payu response', max_length=250)
    transactionId = models.CharField(help_text='payu response', max_length=250)
    processingDate = models.CharField(help_text='payu response', max_length=250)
    # price = models.CharField(help_text='payu response', max_length=250)
    price = models.DecimalField(help_text='payu response', max_digits=10, default=0.0, decimal_places=2)
    # https://blog.bixly.com/accept-only-specific-file-types-in-django-file-upload
    # https://studygyaan.com/django/how-to-upload-and-download-files-in-django
    invoice = models.FileField(help_text='.pdf', upload_to=invoice_file_path , blank=True, null=True, validators=[FileExtensionValidator(['pdf'])])
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
        

class CreditPayment(PaymentAbstract):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    credit_quantity = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name_plural = 'Credit Payments'

    def __str__(self):
        return str(self.student)


class PresignupPayment(PaymentAbstract):
    student = models.OneToOneField(Student, on_delete=models.CASCADE) # before ForeignKey
    credit_quantity = models.PositiveIntegerField(default=0)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)

    class Meta:
        verbose_name_plural = 'Presignup Payments'

    def __str__(self):
        return str(self.student)

class PendingPresignupPayment(PaymentAbstract):
    email = models.EmailField(
        max_length=255, unique=True # before without unique=True
    )
    credit_quantity = models.PositiveIntegerField(default=0)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)

    class Meta:
        verbose_name_plural = 'Pending Presignup Payments'

    def __str__(self):
        return str(self.email)

    def full_name(self):
        # The user is identified by their email address
        return f"{self.first_name} {self.last_name}"


class DebtPayment(PaymentAbstract):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)

    class Meta:
        verbose_name_plural = 'Debt Payments'

    def __str__(self):
        return str(self.student)

class PendingDebtPayment(PaymentAbstract):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)

    class Meta:
        verbose_name_plural = 'Pending Debt Payments'

    def __str__(self):
        return str(self.student)


class PendingCreditPayment(PaymentAbstract):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    credit_quantity = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name_plural = 'Pending Credit Payments'

    def __str__(self):
        return str(self.student)


class UnapprovedTransaction(PaymentAbstract):
    email = models.EmailField(
        max_length=255,
    )

    def __str__(self):
        return str(self.email)


# class CompletedPayment(models.Model):
#     student_id = models.CharField(max_length=250) # in case that change email
#     email = models.EmailField(
#         max_length=255, 
#     )
#     account_type = models.CharField(help_text='presignup or student', max_length=250)
#     # purchased_private_pack_id = models.CharField(help_text='purchased private pack id', max_length=250, blank=True, null=True)
#     purchased_private_pack = models.ForeignKey(PrivatePackPurchased, on_delete=models.CASCADE, blank=True, null=True)
#     pack_name = models.CharField(max_length=250, blank=True, null=True)
#     category = models.CharField(help_text='private, group or credit', max_length=250)
#     price = models.CharField(help_text='credit or $', max_length=250)
#     credit_quantity = models.CharField(help_text='only for credit', max_length=250, blank=True, null=True)
#     processingDate = models.CharField(help_text='payu response', max_length=250, blank=True, null=True)
#     curr = models.CharField(max_length=50, blank=True, null=True)
#     created = models.DateTimeField(auto_now_add=True)
#     updated = models.DateTimeField(auto_now=True)

#     def __str__(self):
#         return str(self.student_id)

