from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import get_object_or_404
from django.conf import settings
from .models import Payment
from .serializers import PaymentSerializer
from endpoints.models import Order, Coupon
import requests

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def payment_list(request):
    qs = Payment.objects.filter(user=request.user).order_by('-created_at')
    serializer = PaymentSerializer(qs, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def payment_detail(request, pk):
    payment = get_object_or_404(Payment, pk=pk, user=request.user)
    serializer = PaymentSerializer(payment)
    return Response(serializer.data)

# Webhook endpoints (AllowAny)
@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def flutterwave_webhook(request):
    payload = request.data
    # In production verify signature header: 'verif-hash' or call verify endpoint
    data = payload.get('data') or payload
    tx_ref = data.get('tx_ref') or data.get('reference')
    flw_ref = data.get('id') or data.get('flw_ref') or data.get('reference')
    status_text = data.get('status') or payload.get('status') or 'unknown'
    amount = data.get('amount') or data.get('charged_amount') or 0
    # find order by tx_ref
    try:
        order = Order.objects.get(tx_ref=tx_ref)
    except Order.DoesNotExist:
        return Response({"detail":"order not found"}, status=404)
    # create or update payment record
    payment, created = Payment.objects.get_or_create(
        order=order,
        tx_ref=tx_ref,
        defaults={
            'user': order.user,
            'provider': 'flutterwave',
            'provider_reference': flw_ref,
            'amount': order.total,
            'status': status_text,
            'metadata': data
        }
    )
    if not created:
        payment.provider_reference = flw_ref
        payment.status = status_text
        payment.metadata = data
        payment.save()
    # update order status on success
    if status_text in ['successful','success','completed','paid']:
        order.status = 'paid'
        order.payment_reference = flw_ref
        order.save()
        if order.coupon and order.coupon.one_time:
            order.coupon.used_by.add(order.user)
        order.user.cart_items.all().delete()
    return Response({"status":"ok"})

@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def paystack_webhook(request):
    payload = request.data
    data = payload.get('data') or payload
    reference = data.get('reference')
    status_text = data.get('status') or payload.get('event')
    tx_ref = data.get('tx_ref') or data.get('reference')
    try:
        order = Order.objects.get(tx_ref=tx_ref)
    except Order.DoesNotExist:
        return Response({"detail":"order not found"}, status=404)
    payment, created = Payment.objects.get_or_create(
        order=order,
        tx_ref=tx_ref,
        defaults={
            'user': order.user,
            'provider': 'paystack',
            'provider_reference': reference,
            'amount': order.total,
            'status': status_text,
            'metadata': data
        }
    )
    if not created:
        payment.provider_reference = reference
        payment.status = status_text
        payment.metadata = data
        payment.save()
    if status_text in ['success','charge.success']:
        order.status = 'paid'
        order.payment_reference = reference
        order.save()
        if order.coupon and order.coupon.one_time:
            order.coupon.used_by.add(order.user)
        order.user.cart_items.all().delete()
    return Response({"status":"ok"})
