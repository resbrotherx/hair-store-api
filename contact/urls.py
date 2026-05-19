from django.urls import path
from .views import contact_us, subscribe

urlpatterns = [
    path('contact/', contact_us, name='contact-us'),
    path('subscribe/', subscribe, name='subscribe'),
]
