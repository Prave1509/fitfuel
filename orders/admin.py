from django.contrib import admin
from .models import Cart, CartItem, Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['item_price', 'item_protein']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display  = ['id', 'customer', 'status', 'payment_method',
                     'payment_status', 'total_price', 'created_at']
    list_filter   = ['status', 'payment_method', 'payment_status']
    list_editable = ['status']
    readonly_fields = ['total_price', 'total_protein',
                       'razorpay_order_id', 'razorpay_payment_id', 'razorpay_signature']
    search_fields = ['customer__username', 'razorpay_payment_id']
    inlines       = [OrderItemInline]
