from django.urls import path
from . import views
from .views import (
    CashierListView, CashierCreateView,
    CashierUpdateView, CashierDeleteView
)

urlpatterns = [
    # Authentication
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Dashboards (role-based)
    path('admin/', views.admin_dashboard, name='admin_dashboard'),
    path('cashier/', views.cashier_dashboard, name='cashier_dashboard'),

    # Profile
    path('profile/', views.profile_view, name='profile'),

    # Cashier Management (Admin only)
    path('cashiers/', CashierListView.as_view(), name='cashier_list'),
    path('cashiers/create/', CashierCreateView.as_view(), name='cashier_create'),
    path('cashiers/<int:pk>/edit/',
         CashierUpdateView.as_view(), name='cashier_update'),
    path('cashiers/<int:pk>/delete/',
         CashierDeleteView.as_view(), name='cashier_delete'),

    # Default redirect
    path('', views.login_view, name='home'),
]
