from enum import unique
from django.db import models
from timezone_field import TimeZoneField
from multiselectfield import MultiSelectField
from django.core.validators import MinValueValidator
# from users.models import CustomUser
from lessons.models import PrivateLevel
from django.contrib.auth import get_user_model
import os
from django.core.validators import FileExtensionValidator
from ckeditor.fields import RichTextField

User = get_user_model()

class PrivacyPolicy(models.Model):
    number = models.PositiveSmallIntegerField(unique=True)
    title = models.CharField(max_length=250)
    term = RichTextField()
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
        # verbose_name_plural = 'Privacy Policies'

    def __str__(self):
        return f"{self.number} - {self.title}"


class StudentPrivacyPolicy(PrivacyPolicy):
    class Meta:
        ordering = ['number']
        verbose_name_plural = 'Student Privacy Policies'


class TeacherPrivacyPolicy(PrivacyPolicy):
    class Meta:
        ordering = ['number']
        verbose_name_plural = 'Teacher Privacy Policies'


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    email_confirmed = models.BooleanField(default=False)
    phone_number = models.CharField(max_length=12, blank=True, null=True)
    timezone = TimeZoneField(default='America/Bogota')
    address = models.CharField(max_length=250, blank=True, null=True)
    postal_code = models.CharField(max_length=20, blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    active_address = models.BooleanField(default=True)

    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

    def __str__(self):
        return self.user


class Student(Profile):
    avatar = models.ImageField(upload_to='avatars/students', default='avatar.png', validators=[FileExtensionValidator(['jpg', 'jpeg', 'png'])])
    balance = models.IntegerField(help_text='credits', validators=[MinValueValidator(0)], default=0)
    privacy_policy = models.BooleanField(verbose_name="privacy policy and service provision agreement", default=False)
    level = models.ForeignKey(PrivateLevel, on_delete=models.CASCADE, blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)
    active_date_of_birth = models.BooleanField(default=True)
    pending_debt = models.DecimalField(help_text='in dollars', max_digits=10, default=0.0, decimal_places=2, blank=True, null=True)
    debt_message = models.TextField(blank=True, null=True)

    def delete(self, *args, **kwargs):
        if os.path.isfile(self.avatar.path):
            os.remove(self.avatar.path)
        super(Student, self).delete(*args, **kwargs)

    def __str__(self):
        return str(f"{self.user.id} - {self.user.full_name()}")

    def full_name(self):
        return str(self.user.full_name())

    def get_privacy_policy(self):
        return str(self.privacy_policy)

class Teacher(Profile):
    
    HOURS_CHOICES = (
                    (0, '12:00 AM'),
                    (1, '01:00 AM'),
                    (2, '02:00 AM'),
                    (3, '03:00 AM'),
                    (4, '04:00 AM'),
                    (5, '05:00 AM'),
                    (6, '06:00 AM'),
                    (7, '07:00 AM'),
                    (8, '08:00 AM'),
                    (9, '09:00 AM'),
                    (10, '10:00 AM'),
                    (11, '11:00 AM'),
                    (12, '12:00 PM'),
                    (13, '01:00 PM'),
                    (14, '02:00 PM'),
                    (15, '03:00 PM'),
                    (16, '04:00 PM'),
                    (17, '05:00 PM'),
                    (18, '06:00 PM'),
                    (19, '07:00 PM'),
                    (20, '08:00 PM'),
                    (21, '09:00 PM'),
                    (22, '10:00 PM'),
                    (23, '11:00 PM'),
                )

    WEEK_DAYS_CHOICES = (
        (0, 'Monday'),
        (1, 'Tuesday'),
        (2, 'Wednesday'),
        (3, 'Thursday'),
        (4, 'Friday'),
        (5, 'Saturday'),
        (6, 'Sunday'),
    )
    
                    
    LANGUAGE_CHOICES = (
        ('english_adults', 'English_Adults'),
        ('english_children', 'English_Children'),
        ('español_adults', 'Español_Adults'),
        ('español_children', 'Español_Children'),
    )
    
    avatar = models.ImageField(upload_to='avatars/teachers', default='avatar.png')
    level = models.ForeignKey(PrivateLevel, on_delete=models.CASCADE, blank=True, null=True)
    privacy_policy = models.BooleanField(verbose_name="privacy policy and service provision agreement", default=False)
    sunday = MultiSelectField(choices=HOURS_CHOICES, verbose_name='Sunday', blank=True, null=True, max_length=100)
    monday = MultiSelectField(choices=HOURS_CHOICES, verbose_name='Monday', blank=True, null=True, max_length=100)
    tuesday = MultiSelectField(choices=HOURS_CHOICES, verbose_name='Tuesday', blank=True, null=True, max_length=100)
    wednesday = MultiSelectField(choices=HOURS_CHOICES, verbose_name='Wednesday', blank=True, null=True, max_length=100)
    thursday = MultiSelectField(choices=HOURS_CHOICES, verbose_name='Thursday', blank=True, null=True, max_length=100)
    friday = MultiSelectField(choices=HOURS_CHOICES, verbose_name='Friday', blank=True, null=True, max_length=100)
    saturday = MultiSelectField(choices=HOURS_CHOICES, verbose_name='Saturday', blank=True, null=True, max_length=100)

    def __str__(self):
        return str(self.user.full_name())

    def full_name(self):
        return str(self.user.full_name())

    def get_privacy_policy(self):
        return str(self.privacy_policy)
