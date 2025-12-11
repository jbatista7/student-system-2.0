from django.urls import path
from .views import pre_signup_activate_view

app_name = 'presignup'

urlpatterns = [
    path('shop/<uidb64>/<token>/', pre_signup_activate_view, name='pre-signup-activate'),
] 