# apps/users/urls.py
from django.urls import path
from .views import signup, login_view, profile

urlpatterns = [
    path('signup/', signup, name='signup'),
    path('login/', login_view, name='login'),
    path('profile/', profile, name='profile'),  # GET current user profile
]
