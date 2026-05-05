from django.urls import path
from . import views

urlpatterns = [
    path('admin/nominees/', views.admin_nominees, name='admin_nominees'),
    path('admin/nominees/create/', views.admin_nominees_create, name='admin_nominees_create'),
    path('admin/nominees/update/<int:id>/', views.admin_nominees_update, name='admin_nominees_update'),
    path('admin/nominees/delete/<int:id>/', views.admin_nominees_delete, name='admin_nominees_delete'),

    path('admin/nominees/add-nominee/', views.admin_nominees_add_nominee, name='admin_nominees_add_nominee'),
    path('admin/nominees/add-nominee/create/', views.admin_nominees_add_nominee_create, name='admin_nominees_add_nominee_create'),
    path('admin/nominees/add-nominee/update/<int:id>/', views.admin_nominees_add_nominee_update, name='admin_nominees_add_nominee_update'),
    path('admin/nominees/add-nominee/delete/<int:id>/', views.admin_nominees_add_nominee_delete, name='admin_nominees_add_nominee_delete'),
    path('admin/get-categories/<int:id>/', views.get_categories_by_event, name='get_categories_by_event'),

    path('user/nominees/', views.user_nominees, name='user_nominees'),
]