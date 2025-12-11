from django.db import models
from django.core.validators import MinValueValidator

# Create your models here.

class CreditPrice(models.Model):
    price = models.DecimalField(help_text='price of 1 credit, in US dollars $', max_digits=10, default=0.0, decimal_places=2)
    image = models.ImageField(upload_to='shop') 
    active_promotion = models.BooleanField(default=False)
    # created = models.DateTimeField(auto_now_add=True)
    # updated = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = 'Credit Price'

    def __str__(self):
        return f"Price of 1 credit - {self.price} USD"


class CreditPromotion(models.Model):
    image = models.ImageField(upload_to='promotion_coins') 
    credits = models.IntegerField(help_text='credits', validators=[MinValueValidator(0)], default=0)
    additional_credits = models.IntegerField(help_text='credits', validators=[MinValueValidator(0)], default=0)
    price = models.DecimalField(help_text='in US dollars $', max_digits=10, default=0.0, decimal_places=2)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = 'Credit Promotion'
        ordering = ['additional_credits']

    def __str__(self):
        return f"{self.credits} credits - {self.price} USD"

    def save(self, *args, **kwargs):
        current_price = CreditPrice.objects.get().price
        self.price = current_price * self.credits
        super().save(*args, **kwargs)

    def get_sum_credits(self):
        return self.credits + self.additional_credits
        
    

