# apps/products/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('product/', views.product_list, name='product-list'),
    path('product/<int:pk>/', views.product_detail, name='product-detail'),
    path('product/<int:pk>/like/', views.like_product, name='product-like'),
    path('product/<int:pk>/rate/', views.rate_product, name='product-rate'),
    path('product/<int:pk>/comment/', views.comment_product, name='product-comment'),
    path('cart/', views.cart_list),
    path('cart/add/', views.cart_add),
    path('coupon/apply/', views.apply_coupon),
    path('checkout/init/', views.checkout_init),
    path('addresses/', views.shipping_addresses),
		path('addresses/<int:pk>/default/', views.set_default_address),

]
