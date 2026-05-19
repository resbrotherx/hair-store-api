# apps/products/serializers.py
from rest_framework import serializers
from .models import *


class CartItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = CartItem
        fields = '__all__'

class ShippingAddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShippingAddress
        fields = '__all__'

class CouponSerializer(serializers.ModelSerializer):
    class Meta:
        model = Coupon
        fields = '__all__'

class OrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = '__all__'

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'

class ProductSerializer(serializers.ModelSerializer):
    related = serializers.PrimaryKeyRelatedField(many=True, read_only=True)
    avg_rating = serializers.SerializerMethodField()
    class Meta:
        model = Product
        fields = '__all__'

    def get_avg_rating(self, obj):
        qs = obj.ratings.all()
        if not qs.exists(): return None
        return round(sum([r.score for r in qs]) / qs.count(), 2)

class LikeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Like
        fields = '__all__'

class RatingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rating
        fields = '__all__'

class CommentSerializer(serializers.ModelSerializer):
    replies = serializers.SerializerMethodField()
    class Meta:
        model = Comment
        fields = ('id','user','product','text','parent','replies','created_at')

    def get_replies(self, obj):
        return CommentSerializer(obj.replies.all(), many=True).data
