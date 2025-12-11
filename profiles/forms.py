from django import forms
#from requests import request
from .models import Student
from django.contrib.auth import get_user_model
from timezone_field import TimeZoneFormField
import pytz


User = get_user_model()

class UserProfileUpdateForm(forms.ModelForm):
    first_name = forms.CharField(label='', label_suffix='', widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder':"Enter first name"}),)
    last_name = forms.CharField(label='', label_suffix='', widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder':"Enter last name"}),)

    class Meta:
        model = User
        fields = (
            'first_name',
            'last_name',
        )

# Create custom widget in your forms.py file.
# class DateInput(forms.DateInput):
#     input_type = 'date'

class StudentUploadForm(forms.ModelForm):
    # https://github.com/mfogel/django-timezone-field/blob/main/tests/test_choices_display_option.py
    # limited_tzs = [
    #     "Asia/Tokyo",
    #     "Asia/Dubai",
    #     "America/Argentina/Buenos_Aires",
    #     "Africa/Nairobi",
    # ]
    # https://sayari3.com/articles/16-how-to-pass-user-object-to-django-form/
    # https://www.appsloveworld.com/coding/python3x/3/python-difference-between-kwargs-pop-and-kwargs-get
    # https://stackoverflow.com/questions/1993014/passing-kwargs-to-django-form
    

    def __init__(self, *args, **kwargs):
        # self.request = kwargs.pop("instance") # store value of request
        st_instance = kwargs.get('instance')
        self.request = kwargs.get('instance')
        super(StudentUploadForm, self).__init__(*args, **kwargs)

        limited_time_zones = []
        for key, value in pytz.country_timezones.items():
            for x in value:
                limited_time_zones.append(x)
        limited_time_zones.sort()

        limited_choices = [(tz, tz) for tz in limited_time_zones]

        st_active_date_of_birth = st_instance.active_date_of_birth
        st_active_address = st_instance.active_address
        self.fields['timezone'] = TimeZoneFormField(choices=limited_choices, widget=forms.Select(attrs={'class': 'form-select', 'selected': st_instance.timezone}))

        if st_active_date_of_birth == True:
            self.fields['date_of_birth'] = forms.DateField(required=False, label='', label_suffix='', widget=forms.DateInput(
                    attrs={'placeholder': 'MM d, yyyy', 'class': 'form-control datepicker', "data-date-autoclose":"true", "autocomplete":"off", "id":"birthday", "onkeydown":"return false", "readonly":"", "style":"background-color: #fff;"}))
        else:
            self.fields['date_of_birth'] = forms.DateField(required=False, label='', label_suffix='', widget=forms.DateInput(
                attrs={'placeholder': 'MM d, yyyy', 'class': 'form-control', "id":"birthday", "onkeydown":"return false", "readonly":"", }))

        if st_active_address == True:
            self.fields['address'] = forms.CharField(required=False, label='', label_suffix='', widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder':"Enter address"}),)
            self.fields['city'] = forms.CharField(required=False, label='', label_suffix='', widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder':"Enter city"}),)
            self.fields['postal_code'] = forms.CharField(required=False, label='', label_suffix='', widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder':"Enter postal code"}),)
        else:
            self.fields['address'] = forms.CharField(required=False, label='', label_suffix='', widget=forms.TextInput(
                attrs={'placeholder': 'Enter address', 'class': 'form-control', "onkeydown":"return false", "readonly":"", }))
            self.fields['city'] = forms.CharField(required=False, label='', label_suffix='', widget=forms.TextInput(
                attrs={'placeholder': 'Enter city', 'class': 'form-control', "onkeydown":"return false", "readonly":"", }))
            self.fields['postal_code'] = forms.CharField(required=False, label='', label_suffix='', widget=forms.TextInput(
                attrs={'placeholder': 'Enter postal code', 'class': 'form-control', "onkeydown":"return false", "readonly":"", }))


    
    class Meta:
        model = Student
        fields = ('avatar', 'timezone', 'phone_number', 'date_of_birth', 'address', 'city', 'postal_code')

    avatar = forms.ImageField(label='', label_suffix='', widget=forms.FileInput(attrs={'class': 'form-control', 'type':'file', 'accept':"image/png, image/jpeg"}),)
    phone_number = forms.CharField(required=False, label='', label_suffix='', widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder':"Enter phone number"}),)

    def clean_date_of_birth(self):
        date_of_birth = self.cleaned_data['date_of_birth']
        # print(self.cleaned_data['date_of_birth'])
        # print(self.request.date_of_birth)
        if self.request.active_date_of_birth == False:
            date_of_birth = self.request.date_of_birth
        return date_of_birth

    def clean_avatar(self):
        avatar = self.cleaned_data['avatar']
        valid_extensions = ['jpg', 'jpeg', 'png']
        # if not avatar:
        #     raise forms.ValidationError('Missing image file')
        extension = avatar.name.rsplit('.' , 1)[ 1].lower()
        if extension not in valid_extensions:
            raise forms.ValidationError('The given URL does not '  \
            'match valid image extensions.' )
        return avatar
  

class TeacherUploadForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        # self.request = kwargs.pop("instance") # store value of request
        st_instance = kwargs.get('instance')
        self.request = kwargs.get('instance')
        super(TeacherUploadForm, self).__init__(*args, **kwargs)

        limited_time_zones = []
        for key, value in pytz.country_timezones.items():
            for x in value:
                limited_time_zones.append(x)
        limited_time_zones.sort()

        limited_choices = [(tz, tz) for tz in limited_time_zones]

        self.fields['timezone'] = TimeZoneFormField(choices=limited_choices, widget=forms.Select(attrs={'class': 'form-select', 'selected': st_instance.timezone}))

    avatar = forms.ImageField(label='', label_suffix='', widget=forms.FileInput(attrs={'class': 'form-control', 'type':'file', 'accept':'image/*'}),)
    phone_number = forms.CharField(required=False, label='', label_suffix='', widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder':"Enter phone number"}),)

    class Meta:
        model = Student
        fields = ('avatar', 'timezone', 'phone_number')


    def clean_avatar(self):
        avatar = self.cleaned_data['avatar']
        valid_extensions = ['jpg', 'jpeg', 'png']
        # if not avatar:
        #     raise forms.ValidationError('Missing image file')

        extension = avatar.name.rsplit('.' , 1)[ 1].lower()
        if extension not in valid_extensions:
            raise forms.ValidationError('The given URL does not '  \
            'match valid image extensions.' )
        return avatar


class EmailForm(forms.ModelForm):
    email = forms.EmailField(required=True, help_text='Required. 254 characters maximum and must be valid', label='', label_suffix='')
    
    class Meta:
        model = User
        fields = ('email',)

    def clean_email(self):
        email = self.cleaned_data.get("email")
        if 'email' in self.changed_data:
            if User.objects.filter(email=email).exists():
                raise forms.ValidationError("The email is already registered, try another")
        return email
