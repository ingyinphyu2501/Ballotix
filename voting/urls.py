from django.urls import path
from . import views

urlpatterns = [
    path('admin/voting/result/', views.admin_voting_result, name='admin_voting_result'),
    path('admin/voting/result/details/<int:id>/', views.admin_voting_result_details, name='admin_voting_result_details'),

    path('user/voting/', views.user_voting, name='user_voting'),
    path('user/voting/create/', views.user_voting_create, name='user_voting_create'),
]