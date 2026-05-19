from django.urls import path
from .views import payment_list, payment_detail, flutterwave_webhook, paystack_webhook

urlpatterns = [
    path('', payment_list, name='payment-list'),
    path('<int:pk>/', payment_detail, name='payment-detail'),
    path('webhook/flutterwave/', flutterwave_webhook, name='flutterwave-webhook'),
    path('webhook/paystack/', paystack_webhook, name='paystack-webhook'),
]
