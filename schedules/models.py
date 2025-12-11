from django.db import models
from profiles.models import Teacher, Student
from lessons.models import PrivatePack, GroupPack
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
# Create your models here.

class PrivatePackPurchased(models.Model):
    STATUS_CHOICES = (
        ('active', 'Active'),
        ('finished', 'Finished'),
    )
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    pack = models.ForeignKey(PrivatePack, on_delete=models.CASCADE)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')
    price = models.DecimalField(help_text='in dollars, only for presignup', max_digits=10, default=0.0, decimal_places=2, blank=True, null=True)
    pack_credits = models.IntegerField(help_text='number between 0 and 500',validators=[MinValueValidator(0), MaxValueValidator(500)], blank=True, null=True)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = 'Private Pack Purchases'


    def __str__(self):
        return str(self.pack)


class PrivateBooking(models.Model):
    STATUS_CHOICES = (
        ('active', 'Active'),
        ('finished', 'Finished'),
    )
    private_pack = models.ForeignKey(PrivatePackPurchased,  on_delete=models.CASCADE)
    # private_pack = models.ForeignKey(PrivatePack,  on_delete=models.CASCADE)
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    lesson_link = models.URLField(blank=True, null=True)
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')
    number_of_lesson = models.IntegerField(validators=[MinValueValidator(0)], default=0)
    date = models.DateTimeField(default=timezone.now)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['date']
        unique_together = [['teacher', 'date'], ['student', 'date']]

    def __str__(self):
        return str(self.student)


class GroupBooking(models.Model):
    #https://discuss.dizzycoding.com/many-to-many-in-list-display-django/
    STATUS_CHOICES = (
        ('open', 'Open'),
        ('ongoing', 'Ongoing'),
        ('finished', 'Finished'),
    )
    group_pack = models.ForeignKey(GroupPack,  on_delete=models.CASCADE)
    pack_credits = models.IntegerField(help_text='number between 0 and 500',validators=[MinValueValidator(0), MaxValueValidator(500)])
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='open')
    start_date = models.DateTimeField(default=timezone.now)
    end_date = models.DateTimeField(default=timezone.now)
    sunday = models.TimeField(blank=True, null=True)
    monday = models.TimeField(blank=True, null=True)
    tuesday = models.TimeField(blank=True, null=True)
    wednesday = models.TimeField(blank=True, null=True)
    thursday = models.TimeField(blank=True, null=True)
    friday = models.TimeField(blank=True, null=True)
    saturday = models.TimeField(blank=True, null=True)
    students = models.ManyToManyField(Student, blank=True)
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    lesson_link = models.URLField(blank=True, null=True)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    def __str__(self):        
        return str(self.group_pack.name)


class GroupAttendance(models.Model):
    groupbooking = models.ForeignKey(GroupBooking,  on_delete=models.CASCADE)
    students = models.ManyToManyField(Student, blank=True)
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    date = models.DateTimeField(default=timezone.now)
    created = models.DateTimeField(auto_now_add=True) 
    updated = models.DateTimeField(auto_now=True) 

    def __str__(self):
        return f"{self.groupbooking}"

