"""
URL configuration for ecommerce_auth project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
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
from django.urls import path
from accounts import views as accounts_views
from django.shortcuts import render
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('register/', accounts_views.register, name='register'),
    path('login/', accounts_views.login, name='login'),
    path('logout/', accounts_views.logout, name='logout'),
    path('activate/<uidb64>/<token>/', accounts_views.activate, name='activate'),
    path('profile/', accounts_views.profile, name='profile'),
    path('profile/edit/', accounts_views.edit_profile, name='edit_profile'),
    path('about/', accounts_views.about, name='about'),
    path('service/', accounts_views.service, name='service'),
    path('contact/', accounts_views.contact, name='contact'),
    path('change-password/', accounts_views.change_password, name='change_password'),
    path('password-reset/', auth_views.PasswordResetView.as_view(template_name='password_reset.html'), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='password_reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', accounts_views.custom_password_reset_confirm, name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(template_name='password_reset_complete.html'), name='password_reset_complete'),
    # Admin URLs
    path('admin-dashboard/', accounts_views.admin_dashboard, name='admin_dashboard'),
    path('admin-users/', accounts_views.admin_user_list, name='admin_user_list'),
    path('admin-users/<int:user_id>/', accounts_views.admin_user_detail, name='admin_user_detail'),
    path('admin-users/<int:user_id>/edit/', accounts_views.admin_user_edit, name='admin_user_edit'),
    path('admin-users/<int:user_id>/delete/', accounts_views.admin_user_delete, name='admin_user_delete'),
    path('admin-users/<int:user_id>/toggle-status/', accounts_views.admin_user_toggle_status, name='admin_user_toggle_status'),
    path('admin-users/<int:user_id>/toggle-verification/', accounts_views.admin_user_toggle_verification, name='admin_user_toggle_verification'),
    path('admin-users/<int:user_id>/reset-password/', accounts_views.admin_user_reset_password, name='admin_user_reset_password'),
    path('', lambda request: render(request, 'home.html'), name='home'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
