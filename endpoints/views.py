# apps/products/views.py
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .models import *
from .serializers import *
from django.shortcuts import get_object_or_404
from decimal import Decimal
import uuid
from django.conf import settings
import requests

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def cart_list(request):
    qs = CartItem.objects.filter(user=request.user)
    return Response(CartItemSerializer(qs, many=True).data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def cart_add(request):
    data = request.data.copy()
    data['user'] = request.user.id
    serializer = CartItemSerializer(data=data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def apply_coupon(request):
    code = request.data.get('code')
    coupon = get_object_or_404(Coupon, code=code, active=True)
    if coupon.one_time and request.user in coupon.used_by.all():
        return Response({"detail":"Coupon already used"}, status=status.HTTP_400_BAD_REQUEST)
    return Response(CouponSerializer(coupon).data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def checkout_init(request):
    # create order snapshot, return payment init url for Flutterwave or Paystack
    shipping_id = request.data.get('shipping_address')
    coupon_code = request.data.get('coupon')
    shipping = get_object_or_404(ShippingAddress, id=shipping_id, user=request.user)
    items_qs = CartItem.objects.filter(user=request.user)
    items = []
    total = Decimal('0.00')
    for it in items_qs:
        items.append({
            "product_id": it.product.id,
            "name": it.product.name,
            "qty": it.quantity,
            "price": str(it.product.price),
            "size": it.selected_size,
            "inches": it.selected_inches,
        })
        total += it.product.price * it.quantity

    coupon = None
    if coupon_code:
        try:
            coupon = Coupon.objects.get(code=coupon_code, active=True)
            if coupon.one_time and request.user in coupon.used_by.all():
                return Response({"detail":"Coupon already used"}, status=status.HTTP_400_BAD_REQUEST)
            discount = (total * Decimal(coupon.discount_percent) / Decimal(100)).quantize(Decimal('0.01'))
            total -= discount
        except Coupon.DoesNotExist:
            return Response({"detail":"Invalid coupon"}, status=status.HTTP_400_BAD_REQUEST)

    tx_ref = str(uuid.uuid4())
    order = Order.objects.create(
        user=request.user,
        items=items,
        total=total,
        shipping_address=shipping,
        coupon=coupon,
        status='pending',
        tx_ref=tx_ref
    )

    # Example: initialize Flutterwave payment
    # Build payload and call Flutterwave init endpoint
    # Return payment_url to frontend
    # For brevity, return order id and tx_ref
    return Response({"order_id": order.id, "tx_ref": tx_ref, "payment_provider":"flutterwave_or_paystack"})

@api_view(['GET'])
@permission_classes([AllowAny])
def product_list(request):
    qs = Product.objects.all()
    serializer = ProductSerializer(qs, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([AllowAny])
def product_detail(request, pk):
    p = get_object_or_404(Product, pk=pk)
    serializer = ProductSerializer(p)
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def like_product(request, pk):
    p = get_object_or_404(Product, pk=pk)
    like, created = Like.objects.get_or_create(user=request.user, product=p)
    if not created:
        like.delete()
        return Response({"status":"unliked"})
    return Response({"status":"liked"})

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def rate_product(request, pk):
    p = get_object_or_404(Product, pk=pk)
    data = request.data.copy()
    data['product'] = p.id
    data['user'] = request.user.id
    serializer = RatingSerializer(data=data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def comment_product(request, pk):
    p = get_object_or_404(Product, pk=pk)
    data = request.data.copy()
    data['product'] = p.id
    data['user'] = request.user.id
    serializer = CommentSerializer(data=data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET','POST'])
@permission_classes([IsAuthenticated])
def shipping_addresses(request):
    if request.method == 'GET':
        qs = ShippingAddress.objects.filter(user=request.user)
        serializer = ShippingAddressSerializer(qs, many=True)
        return Response(serializer.data)
    data = request.data.copy()
    data['user'] = request.user.id
    serializer = ShippingAddressSerializer(data=data)
    if serializer.is_valid():
        if serializer.validated_data.get('is_default'):
            ShippingAddress.objects.filter(user=request.user).update(is_default=False)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def set_default_address(request, pk):
    addr = get_object_or_404(ShippingAddress, pk=pk, user=request.user)
    ShippingAddress.objects.filter(user=request.user).update(is_default=False)
    addr.is_default = True
    addr.save()
    return Response({"status":"default set"})
