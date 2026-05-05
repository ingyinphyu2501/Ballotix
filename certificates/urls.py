from django.urls import path
from . import views

urlpatterns = [
    path('user/voting/certificate/<int:id>/', views.user_voting_certificate, name='user_voting_certificate'),
]