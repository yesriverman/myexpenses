# core/urls.py
from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    path('incomes/', views.income_list, name='income_list'),
    path('add_income/', views.add_income, name='add_income'),
    path('incomes/<int:income_id>/edit/', views.income_edit, name='income_edit'),
    path('incomes/<int:income_id>/delete/', views.income_delete, name='income_delete'),

    path('expenses/add/', views.expense_add_view, name='expense_add'),
    path('expenses/', views.expense_list, name='expense_list'),
    path('expenses/create/', views.expense_create, name='expense_create'),
    path('expenses/<int:expense_id>/edit/', views.expense_edit, name='expense_edit'),
    path('expenses/<int:expense_id>/delete/', views.expense_delete, name='expense_delete'),
    path('expense_list_view/', views.expense_list_view, name='expense_list_view'),    
    
    path('groups/', views.group_list, name='group_list'),
    path('groups/create/', views.group_create, name='group_create'),
    path('groups/<int:group_id>/edit/', views.group_edit, name='group_edit'),
    path('groups/<int:group_id>/delete/', views.group_delete, name='group_delete'),
    path('groups/<int:pk>/up/', views.move_group_up, name='move_group_up'),
    path('groups/<int:pk>/down/', views.move_group_down, name='move_group_down'),    
    
    path('labels/', views.label_list, name='label_list'),
    path('labels/create/', views.label_create, name='label_create'),
    path('labels/<int:label_id>/edit/', views.label_edit, name='label_edit'),
    path('labels/<int:label_id>/delete/', views.label_delete, name='label_delete'),
    path('labels/<int:pk>/up/', views.move_label_up, name='label_move_up'),
    path('labels/<int:pk>/down/', views.move_label_down, name='label_move_down'),
    
    
    path('home', views.home, name='home'),
    
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.edit_profile_view, name='edit_profile'),
    
    
    path('otp/request/', views.request_otp_view, name='request_otp'),
    path('verify-otp/', views.verify_otp_view, name='verify_otp'),
    path('reset-password/<int:user_id>/', views.reset_password_view, name='reset_password'),
    

    path('change-password/', auth_views.PasswordChangeView.as_view(
        template_name='change_password.html',
        success_url='/profile/'  # or wherever you want to redirect
    ), name='change_password'),
    
    path('reset-password/', auth_views.PasswordResetView.as_view(
        template_name='custuser/password_reset_form.html',
        email_template_name='custuser/password_reset_email.html',
        success_url='/reset-password/done/'
    ), name='password_reset'),

    path('reset-password/done/', auth_views.PasswordResetDoneView.as_view(
        template_name='custuser/password_reset_done.html'
    ), name='password_reset_done'),

    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='custuser/password_reset_confirm.html',
        success_url='/reset-password/complete/'
    ), name='password_reset_confirm'),

    path('reset-password/complete/', auth_views.PasswordResetCompleteView.as_view(
        template_name='custuser/password_reset_complete.html'
    ), name='password_reset_complete'),




    
    path('dashboard/', views.dashboard, name='dashboard'),
    
    path('groups/<int:group_id>/labels/', views.labels_by_group, name='labels_by_group'),

    path('setup_all_groups_view/', views.setup_all_groups_view, name='setup_all_groups_view'),
 
    # path('setup/<int:group_id>/', views.setup_expense_step, name='setup_expense_step'),

    path('welcome_view/', views.welcome_view, name='welcome_view'),
    
    path('annual_expense_setup/', views.annual_expense_setup, name='annual_expense_setup'),

    path('monthly_expense_setup/', views.monthly_expense_setup, name='monthly_expense_setup'),



]
