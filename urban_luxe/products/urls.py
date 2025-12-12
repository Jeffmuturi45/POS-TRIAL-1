from django.urls import path
from . import views

urlpatterns = [
    # Product CRUD
    path('', views.product_list, name='product_list'),
    path('create/', views.product_create, name='product_create'),
    path('<int:pk>/', views.product_detail, name='product_detail'),
    path('<int:pk>/edit/', views.product_update, name='product_update'),
    path('<int:pk>/delete/', views.product_delete, name='product_delete'),

    # Bulk operations
    path('bulk-import/', views.bulk_import_view, name='product_bulk_import'),

    # AJAX endpoints
    path('api/sizes/', views.get_sizes_json, name='get_sizes_json'),
    path('api/colors/', views.get_colors_json, name='get_colors_json'),
]
