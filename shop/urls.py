from django.urls import path
from .views import grouppack_view, get_grouplesson, privatepack_view, get_privatelesson, payu_presignup, payu_credit, get_signature, shopping, credit_promotion


app_name = 'shop'


urlpatterns = [
    path('group-lessons/', grouppack_view, name='group-lesson-shop'),
    path('group-lessons/<int:pk>/get/', get_grouplesson, name='group-lesson-get'),
    path('private-lessons/', privatepack_view, name='private-lesson-shop'),
    path('private-lessons/<int:pk>/get/', get_privatelesson, name='private-lesson-get'),
    path('signature/get/', get_signature, name='signature-get'),
    path('presignup-privatelesson/<int:pk>/', payu_presignup, name='payu_presignup'),
    # path('pay-debt/', pay_debt, name='pay-debt'),
    path('credit/', payu_credit, name='payu_credit'),
    path('my-shopping/', shopping, name='shopping'),
    path('credit-promotion/', credit_promotion, name='credit-promotion'),
    path('payment-completed/<slug:txstate>/', payu_credit, name='payu_completed'),
    path('payment-failure/<slug:txstate>/', payu_credit, name='payu_failure'),
]
