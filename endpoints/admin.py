from django.contrib import admin
from .models import *

@admin.register(ShippingAddress)
class ShippingAddressAdmin(admin.ModelAdmin):
    list_display = ('user','full_name','city','country','is_default')

@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ('code','discount_percent','one_time','active')

@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('user','product','quantity','added_at')

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id','user','total','status','created_at')
    readonly_fields = ('created_at',)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    search_fields = ('name',)
    prepopulated_fields = {"slug": ("name",)}

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'created_at')
    list_filter = ('category',)
    search_fields = ('name', 'description')
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ('created_at',)
    filter_horizontal = ('related',)
    fieldsets = (
        (None, {
            'fields': ('name','slug','category','price','image','description')
        }),
        ('Variants', {
            'fields': ('inches','sizes','types','related')
        }),
        ('Meta', {
            'fields': ('created_at',)
        }),
    )

@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ('user','product','created_at')
    search_fields = ('user__username','product__name')
    readonly_fields = ('created_at',)

@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ('user','product','score','created_at')
    list_filter = ('score',)
    search_fields = ('user__username','product__name','review')
    readonly_fields = ('created_at',)

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('user','product','short_text','created_at')
    search_fields = ('user__username','product__name','text')
    readonly_fields = ('created_at',)

    def short_text(self, obj):
        return (obj.text[:75] + '...') if len(obj.text) > 75 else obj.text
    short_text.short_description = 'Comment'
