from django.db import models
from django.contrib.auth.models import User
from endpoints.models import Order

class Payment(models.Model):
    PROVIDER_CHOICES = (('flutterwave','flutterwave'),('paystack','paystack'),('manual','manual'))
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='payments')
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='payments')
    provider = models.CharField(max_length=50, choices=PROVIDER_CHOICES)
    provider_reference = models.CharField(max_length=255, blank=True, null=True)
    tx_ref = models.CharField(max_length=255, blank=True, null=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=50)  # pending, successful, failed
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.provider} {self.amount} - {self.status}"
