from django.urls import path
from . import views

urlpatterns = [
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/update/<int:item_id>/', views.update_cart, name='update_cart'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('checkout/', views.checkout_view, name='checkout'),
    path('payment/<int:order_id>/', views.payment_simulation, name='payment_simulation'),
    path('orders/', views.order_history, name='order_history'),
    path('order/<int:pk>/', views.order_detail, name='order_detail'),
    path('farmer/orders/', views.farmer_orders, name='farmer_orders'),
    path('farmer/order/<int:pk>/update/', views.update_order_status, name='update_order_status'),
    path('review/add/<int:product_id>/', views.add_review, name='add_review'),
]
