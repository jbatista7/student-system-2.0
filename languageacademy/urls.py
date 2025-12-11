"""languageacademy URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from .views import login_view, logout_view
from .views import HomeRedirectView
# from schedules.views import privatebooking_active_view


from django.contrib.auth import views as auth_views
from django.urls import reverse_lazy

urlpatterns = [
    # path('admin/dynamic_raw_id/', include('dynamic_raw_id.urls')),
    path('admin/', admin.site.urls),
    path('', HomeRedirectView.as_view()), 
    path('schedules/', include('schedules.urls', namespace='schedules')),
    path('profile/', include('profiles.urls', namespace='profiles')), 
    path('accounts/', include('accounts.urls', namespace='accounts')),
    path('lessons/', include('lessons.urls', namespace='lessons')),
    path('shop/', include('shop.urls', namespace='shop')),
    path('payment/', include('payment.urls', namespace='payment')),
    path('presignup/', include('presignup.urls', namespace='presignup')),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),

    path(
        'accounts/password_reset/',
        auth_views.PasswordResetView.as_view(
            template_name='accounts/password-reset.html',
            email_template_name='accounts/password-reset-email.html',
            subject_template_name='accounts/password-reset-subject.txt',
            success_url = reverse_lazy('accounts:password-reset-done-view')
        ),
        name='admin_password_reset',
    ),
    # path(
    #     'admin/password_reset/done/',
    #     auth_views.PasswordResetDoneView.as_view(),
    #     name='password_reset_done',
    # ),
    # path(
    #     'reset/<uidb64>/<token>/',
    #     auth_views.PasswordResetConfirmView.as_view(),
    #     name='password_reset_confirm',
    # ),
    # path(
    #     'reset/done/',
    #     auth_views.PasswordResetCompleteView.as_view(),
    #     name='password_reset_complete',
    # ),
]

urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

admin.site.site_header = 'Dashboard Administration'
admin.site.index_title = 'Manage the Language Academy site'
admin.site.site_title = 'Dashboard Administration'
