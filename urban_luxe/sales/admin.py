from django.contrib import admin
from .models import Sale, SaleItem, Cart, CartItem


class SaleItemInline(admin.TabularInline):
    model = SaleItem
    extra = 0
    readonly_fields = ('product_name', 'product_sku',
                       'product_size', 'unit_price', 'total_price')
    can_delete = False


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ('transaction_id', 'customer', 'cashier',
                    'total_amount', 'payment_method', 'payment_status', 'created_at')
    list_filter = ('payment_method', 'payment_status', 'created_at')
    search_fields = ('transaction_id', 'customer__username',
                     'cashier__username')
    readonly_fields = ('transaction_id', 'created_at',
                       'updated_at', 'subtotal', 'tax_amount', 'total_amount')
    inlines = [SaleItemInline]
    fieldsets = (
        ('Transaction Details', {
            'fields': ('transaction_id', 'customer', 'cashier')
        }),
        ('Payment Information', {
            'fields': ('payment_method', 'payment_status', 'amount_tendered', 'change_given')
        }),
        ('Amounts', {
            'fields': ('subtotal', 'tax_amount', 'discount_amount', 'total_amount')
        }),
        ('Notes', {
            'fields': ('notes',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(SaleItem)
class SaleItemAdmin(admin.ModelAdmin):
    list_display = ('sale', 'product_name', 'quantity',
                    'unit_price', 'total_price')
    list_filter = ('created_at',)
    search_fields = ('product_name', 'product_sku', 'sale__transaction_id')
    readonly_fields = ('product_name', 'product_sku',
                       'product_size', 'unit_price', 'total_price', 'created_at')


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'total_items',
                    'subtotal', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('user__username', 'session_id')


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('cart', 'product', 'quantity', 'unit_price', 'total_price')
    list_filter = ('created_at',)
    search_fields = ('product__name', 'cart__user__username')
