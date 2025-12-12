from django.db import models
from django.utils.translation import gettext_lazy as _
from accounts.models import User
from products.models import Product
import uuid


class Sale(models.Model):
    """Sales transaction model"""

    PAYMENT_METHODS = [
        ('cash', 'Cash'),
        ('mpesa', 'M-Pesa'),
        ('card', 'Credit/Debit Card'),
        ('bank_transfer', 'Bank Transfer'),
        ('other', 'Other'),
    ]

    TRANSACTION_STATUS = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('refunded', 'Refunded'),
    ]

    transaction_id = models.CharField(
        max_length=50, unique=True, default=uuid.uuid4, editable=False)
    customer = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name='sales')
    cashier = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name='processed_sales')

    # Payment details
    payment_method = models.CharField(
        max_length=20, choices=PAYMENT_METHODS, default='cash')
    payment_status = models.CharField(
        max_length=20, choices=TRANSACTION_STATUS, default='completed')

    # Amounts
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax_amount = models.DecimalField(
        max_digits=12, decimal_places=2, default=0)
    discount_amount = models.DecimalField(
        max_digits=12, decimal_places=2, default=0)
    total_amount = models.DecimalField(
        max_digits=12, decimal_places=2, default=0)

    # Customer payment
    amount_tendered = models.DecimalField(
        max_digits=12, decimal_places=2, default=0)
    change_given = models.DecimalField(
        max_digits=12, decimal_places=2, default=0)

    # Notes
    notes = models.TextField(blank=True, null=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Sale #{self.transaction_id} - ${self.total_amount}"

    @property
    def items_count(self):
        """Count of items in sale"""
        return self.sale_items.count()

    class Meta:
        verbose_name = 'Sale'
        verbose_name_plural = 'Sales'
        ordering = ['-created_at']


class SaleItem(models.Model):
    """Individual items in a sale"""
    sale = models.ForeignKey(
        Sale, on_delete=models.CASCADE, related_name='sale_items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)

    # Track original product details at time of sale
    product_name = models.CharField(max_length=200)
    product_sku = models.CharField(max_length=50)
    product_size = models.CharField(max_length=10)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.product_name} x{self.quantity} = ${self.total_price}"

    def save(self, *args, **kwargs):
        # Calculate total price
        self.total_price = self.quantity * self.unit_price

        # Save product details
        if self.product:
            self.product_name = self.product.name
            self.product_sku = self.product.sku
            self.product_size = self.product.size

        super().save(*args, **kwargs)

    class Meta:
        verbose_name = 'Sale Item'
        verbose_name_plural = 'Sale Items'
        ordering = ['-created_at']


class Cart(models.Model):
    """Shopping cart for POS system"""
    session_id = models.CharField(max_length=100, blank=True, null=True)
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    @property
    def total_items(self):
        return sum(item.quantity for item in self.cart_items.all())

    @property
    def subtotal(self):
        return sum(item.total_price for item in self.cart_items.all())

    def __str__(self):
        return f"Cart - {self.user.username if self.user else 'Anonymous'}"

    class Meta:
        verbose_name = 'Cart'
        verbose_name_plural = 'Carts'


class CartItem(models.Model):
    """Items in shopping cart"""
    cart = models.ForeignKey(
        Cart, on_delete=models.CASCADE, related_name='cart_items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    unit_price = models.DecimalField(
        max_digits=10, decimal_places=2, blank=True, null=True)
    total_price = models.DecimalField(
        max_digits=10, decimal_places=2, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        # Set unit price from product if not set
        if not self.unit_price and self.product:
            self.unit_price = self.product.selling_price

        # Calculate total price
        if self.unit_price:
            self.total_price = self.quantity * self.unit_price

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.product.name} x{self.quantity}"

    class Meta:
        verbose_name = 'Cart Item'
        verbose_name_plural = 'Cart Items'
        unique_together = ['cart', 'product']
