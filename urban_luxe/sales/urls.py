from django.urls import path
from . import views

urlpatterns = [
    path('pos/', views.pos_screen, name='pos'),
    path('list/', views.sales_list, name='sales_list'),
]
