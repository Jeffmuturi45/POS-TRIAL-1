from django.urls import path
from . import views

urlpatterns = [
    path('settings/', views.theme_settings, name='theme_settings'),
]
