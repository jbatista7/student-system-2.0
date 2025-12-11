#from tabnanny import verbose
from email.policy import default
from tokenize import group
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
# Create your models here.

class PrivateLevel(models.Model):
    name = models.CharField(max_length=50)

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'private level'

    def __str__(self):
        return str(self.name)


class PrivatePack(models.Model):
    name = models.CharField(max_length=200)
    image = models.ImageField(upload_to='level') 
    description = models.TextField(max_length=500)
    level = models.ForeignKey(PrivateLevel, on_delete=models.CASCADE)
    number_of_lessons = models.IntegerField(help_text='number between 1 and 200',validators=[MinValueValidator(1), MaxValueValidator(200)])
    pack_credits = models.IntegerField(help_text='number between 0 and 500',validators=[MinValueValidator(0), MaxValueValidator(500)])
    price = models.DecimalField(help_text='in US dollars $', max_digits=10, default=0.0, decimal_places=2)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return str(self.name)
        

class GroupPack(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(max_length=500)
    number_of_students = models.IntegerField(help_text='number between 2 and 50', validators=[MinValueValidator(2), MaxValueValidator(50)])
    # pack_credits = models.IntegerField(help_text='number between 0 and 500',validators=[MinValueValidator(0), MaxValueValidator(500)])
    image = models.ImageField(upload_to='packs/group')
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return str(self.name)


class SupportAndSales(models.Model):
    name = models.CharField(max_length=100)
    supportUrl = models.URLField(verbose_name='link')

    class Meta:
        verbose_name_plural = 'Support and sales'

    def __str__(self):
        return str(self.name)


class Magazines(models.Model):
    name = models.CharField(max_length=100)
    magazineUrl = models.URLField(verbose_name='link')

    class Meta:
        verbose_name_plural = 'Magazines'

    def __str__(self):
        return str(self.name)