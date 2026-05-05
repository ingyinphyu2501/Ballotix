"""
URL configuration for Ballotix project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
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
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include, reverse_lazy
from django.views.generic import TemplateView
from django.contrib.auth import views as auth_views

from accounts.forms import BootstrapPasswordChangeForm

urlpatterns = [
    path('django/admin/', admin.site.urls),
    path('', TemplateView.as_view(template_name='authentication/login.html'), name='login' ),
    path('', include('accounts.urls')),
    path('', include('events.urls')),
    path('', include('categories.urls')),
    path('', include('nominees.urls')),
    path('', include('voting.urls')),
    path('', include('certificates.urls')),

    path(
        'admin/password-change/',
        auth_views.PasswordChangeView.as_view(
            form_class=BootstrapPasswordChangeForm,
            template_name='admin/profile/change-password.html',
            success_url=reverse_lazy('admin_events')
        ),
        name='admin_password_change'
    ),
    path(
            'user/password-change/',
            auth_views.PasswordChangeView.as_view(
                form_class=BootstrapPasswordChangeForm,
                template_name='user/profile/change-password.html',
                success_url=reverse_lazy('user_events')
            ),
            name='user_password_change'
        ),

]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
