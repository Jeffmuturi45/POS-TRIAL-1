from django.db import models
from django.utils.translation import gettext_lazy as _
from accounts.models import User
from sales.models import Sale
from products.models import Product
import json


class DailySalesReport(models.Model):
    """Daily sales report snapshot"""
    date = models.DateField(unique=True)
    total_sales = models.IntegerField(default=0)
    total_revenue = models.DecimalField(
        max_digits=12, decimal_places=2, default=0)
    total_items_sold = models.IntegerField(default=0)
    average_transaction_value = models.DecimalField(
        max_digits=10, decimal_places=2, default=0)

    # Payment method breakdown
    cash_sales = models.DecimalField(
        max_digits=12, decimal_places=2, default=0)
    mpesa_sales = models.DecimalField(
        max_digits=12, decimal_places=2, default=0)
    card_sales = models.DecimalField(
        max_digits=12, decimal_places=2, default=0)

    # Top products (store as JSON)
    top_products = models.JSONField(default=dict, blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Daily Report - {self.date}"

    class Meta:
        verbose_name = 'Daily Sales Report'
        verbose_name_plural = 'Daily Sales Reports'
        ordering = ['-date']


class MonthlySalesReport(models.Model):
    """Monthly sales report"""
    month = models.DateField(unique=True)  # Store as first day of month
    total_sales = models.IntegerField(default=0)
    total_revenue = models.DecimalField(
        max_digits=15, decimal_places=2, default=0)
    total_items_sold = models.IntegerField(default=0)
    average_daily_revenue = models.DecimalField(
        max_digits=12, decimal_places=2, default=0)

    # Monthly trends
    best_day = models.DateField(null=True, blank=True)
    best_day_revenue = models.DecimalField(
        max_digits=12, decimal_places=2, default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Monthly Report - {self.month.strftime('%B %Y')}"

    @property
    def month_name(self):
        return self.month.strftime('%B %Y')

    class Meta:
        verbose_name = 'Monthly Sales Report'
        verbose_name_plural = 'Monthly Sales Reports'
        ordering = ['-month']


class LowStockAlert(models.Model):
    """Low stock alerts for products"""
    SEVERITY_CHOICES = [
        ('low', 'Low Stock'),
        ('critical', 'Critical Stock'),
        ('out_of_stock', 'Out of Stock'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('acknowledged', 'Acknowledged'),
        ('resolved', 'Resolved'),
    ]

    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name='stock_alerts')
    current_stock = models.IntegerField()
    threshold = models.IntegerField()
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES)
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='pending')
    acknowledged_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True)
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.product.name} - {self.severity} ({self.current_stock} left)"

    class Meta:
        verbose_name = 'Low Stock Alert'
        verbose_name_plural = 'Low Stock Alerts'
        ordering = ['-created_at']
