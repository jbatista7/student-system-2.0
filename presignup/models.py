from django.db import models
from django.shortcuts import reverse
from lessons.models import PrivateLevel
from payment.utils import CURRENCY_CHOICES

# Create your models here.


class Presignup(models.Model):
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    curr = models.CharField(max_length=50, choices=CURRENCY_CHOICES, default='USD') #help_text='select currency'
    email = models.EmailField(
        verbose_name='email address',
        max_length=255,
        unique=True,
    )
    credit_quantity = models.PositiveIntegerField(default=0)
    level = models.ForeignKey(PrivateLevel, on_delete=models.CASCADE)

    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.email} - {self.credit_quantity}"

    def get_absolute_url(self):
        return reverse("shop:payu_payments", kwargs={"pk": self.pk})

    def full_name(self):
        # The user is identified by their email address
        return f"{self.first_name} {self.last_name}"
    