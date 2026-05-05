from django.urls import path
from . import views

urlpatterns = [
    path('admin/events/', views.admin_events, name='admin_events'),
    path('admin/events/create', views.admin_events_create, name='admin_events_create'),
    path('admin/events/update/<int:id>', views.admin_events_update, name='admin_events_update'),
    path('admin/events/delete/<int:id>', views.admin_events_delete, name='admin_events_delete'),
    #path('admin/events/status/change/<int:id>/', views.admin_events_update_status, name='admin_events_status_change'),
    path('admin/events/details/<int:id>/', views.admin_events_details, name='admin_events_details'),
    path('admin/events/approval/', views.admin_events_approval, name='admin_events_approval'),
    path('admin/events/approval/details/<int:id>/', views.admin_events_approval_details, name='admin_events_approval_details'),
    path('admin/events/approval/status/change/<int:id>/', views.admin_events_approval_status_update, name='admin_events_approval_status_update'),

    path('user/events/', views.user_events, name='user_events'),
    path('user/events/details/<int:id>/', views.user_events_details, name='user_events_details'),
]