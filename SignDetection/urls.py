"""
URL configuration for SignDetection project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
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
from django.urls import path, re_path

from SignDetection import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('about/', views.about),
    path('help/', views.help),
    path('contact/', views.contact),
    path('learnsigns/', views.learnsigns),
    path('contact/mail', views.mail, name='mail'),
    path('live_feed/', views.live_feed, name='live_feed'),
    path('signdetector/', views.signdetector),
    path('signdetector/releasevideo/', views.release_video),
    path('contact/alert/', views.alert_view, name='alert'),


]
