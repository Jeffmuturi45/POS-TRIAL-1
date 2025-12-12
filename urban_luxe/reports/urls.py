from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard_reports, name='reports_dashboard'),
    path('daily/', views.daily_report, name='daily_report'),
]
