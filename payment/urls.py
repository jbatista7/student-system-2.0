from django.urls import path
from .views import payu_student_response, payu_presignup_response, payu_debt_response, payu_promotion_response

app_name = 'payment'

urlpatterns = [
    path('student/response/', payu_student_response, name='payu_student_response'),
    path('presignup/response/', payu_presignup_response, name='payu_presignup_response'),
    path('debt/response/', payu_debt_response, name='payu-debt-response'),
    path('promotion/response/', payu_promotion_response, name='payu-promotion-response'),
]