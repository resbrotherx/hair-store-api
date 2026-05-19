from rest_framework import serializers
from .models import BlogPost, BlogComment

class BlogPostSerializer(serializers.ModelSerializer):
    class Meta:
        model = BlogPost
        fields = '__all__'

class BlogCommentSerializer(serializers.ModelSerializer):
    replies = serializers.SerializerMethodField()
    class Meta:
        model = BlogComment
        fields = ('id','post','user','name','email','text','parent','replies','created_at')

    def get_replies(self, obj):
        qs = obj.replies.all()
        return BlogCommentSerializer(qs, many=True).data
