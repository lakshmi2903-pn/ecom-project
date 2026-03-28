from django.urls import path
from . import views

urlpatterns = [
    path('', views.store, name="store"),
    
    # User Registration
    path('register/', views.register, name="register"), # ADD THIS LINE
    
    path('cart/', views.cart, name="cart"), 
    path('update_item/', views.updateItem, name="update_item"),
    path('product/<int:pk>/', views.product_detail, name="product_detail"),
    path('checkout/', views.checkout, name="checkout"),
    path('process_payment/', views.process_payment, name="process_payment"),
    path('payment-success/', views.payment_success, name="payment-success"),
]
