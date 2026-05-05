from django.urls import path

from . import views

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path("admin/calendar/", views.admin_calendar, name="admin_calendar"),

    path('user/home/', views.user_home, name='user_home'),

    path('admin/new', views.admin_new, name='admin_new'),
    path('admin/admins/list', views.admin_admins_list, name='admin_admins_list'),
    path('admin/users/list', views.admin_users_list, name='admin_users_list'),
    path('admin/users/history/<int:id>', views.admin_users_history, name='admin_users_history'),
    path('admin/profile/edit/', views.admin_profile_update, name='admin_profile_edit'),

    path('user/profile/edit/', views.user_profile_update, name='user_profile_edit'),
]