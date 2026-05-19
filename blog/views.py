from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .models import BlogPost, BlogComment
from .serializers import BlogPostSerializer, BlogCommentSerializer
from django.shortcuts import get_object_or_404

@api_view(['GET'])
@permission_classes([AllowAny])
def blog_list(request):
    qs = BlogPost.objects.filter(published=True).order_by('-created_at')
    serializer = BlogPostSerializer(qs, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([AllowAny])
def blog_detail(request, pk):
    post = get_object_or_404(BlogPost, pk=pk, published=True)
    serializer = BlogPostSerializer(post)
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def blog_create(request):
    data = request.data.copy()
    data['author'] = request.user.id
    serializer = BlogPostSerializer(data=data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([AllowAny])
def blog_comment(request, pk):
    post = get_object_or_404(BlogPost, pk=pk, published=True)
    data = request.data.copy()
    data['post'] = post.id
    # if authenticated, attach user
    if request.user and request.user.is_authenticated:
        data['user'] = request.user.id
    serializer = BlogCommentSerializer(data=data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
