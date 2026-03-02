from django.urls import path
from . import views

urlpatterns = [
    path('products/', views.product_list, name='product_list'),
    path('product/<slug:slug>/', views.product_detail, name='product_detail'),
    path('farmer/products/', views.farmer_product_list, name='farmer_product_list'),
    path('farmer/products/add/', views.add_product, name='add_product'),
    path('farmer/products/<int:pk>/edit/', views.edit_product, name='edit_product'),
    path('farmer/products/<int:pk>/delete/', views.delete_product, name='delete_product'),
]
