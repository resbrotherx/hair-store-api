from django.contrib import admin
from .models import ContactMessage, Subscription

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('email','subject','created_at')
    readonly_fields = ('created_at',)

@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ('email','created_at')
    readonly_fields = ('created_at',)
