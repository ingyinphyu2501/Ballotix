from django.urls import path

from . import views

urlpatterns = [
    path('admin/categories/', views.admin_categories, name='admin_categories'),
    path('admin/categories/create/', views.admin_categories_create, name='admin_category_create'),
    path('admin/categories/update/<int:id>/', views.admin_categories_update, name='admin_category_update'),
    path('admin/categories/delete/<int:id>/', views.admin_categories_delete, name='admin_category_delete'),
]