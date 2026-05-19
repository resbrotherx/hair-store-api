from django.urls import path
from .views import blog_list, blog_detail, blog_create, blog_comment

urlpatterns = [
    path('', blog_list, name='blog-list'),
    path('create/', blog_create, name='blog-create'),
    path('<int:pk>/', blog_detail, name='blog-detail'),
    path('<int:pk>/comment/', blog_comment, name='blog-comment'),
]
