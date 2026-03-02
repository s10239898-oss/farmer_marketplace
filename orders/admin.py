from django.contrib import admin
from .models import Cart, CartItem, Order, OrderItem, Review, PromoCode


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('price_at_time',)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'buyer', 'farmer', 'status', 'payment_method', 'payment_status', 'total_amount', 'order_date')
    list_filter = ('status', 'payment_method', 'payment_status', 'delivery_method')
    search_fields = ('buyer__username', 'farmer__username')
    inlines = [OrderItemInline]


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('buyer', 'product', 'rating', 'created_at')
    list_filter = ('rating',)


@admin.register(PromoCode)
class PromoCodeAdmin(admin.ModelAdmin):
    list_display = ('code', 'discount_percent', 'used_count', 'max_uses', 'valid_from', 'valid_to', 'is_active')

admin.site.register(Cart)
admin.site.register(CartItem)
