from django.contrib import admin
from .models import DailySalesReport, MonthlySalesReport, LowStockAlert


@admin.register(DailySalesReport)
class DailySalesReportAdmin(admin.ModelAdmin):
    list_display = ('date', 'total_sales', 'total_revenue',
                    'total_items_sold', 'average_transaction_value')
    list_filter = ('date',)
    search_fields = ('date',)
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-date',)


@admin.register(MonthlySalesReport)
class MonthlySalesReportAdmin(admin.ModelAdmin):
    list_display = ('month', 'month_name', 'total_sales',
                    'total_revenue', 'total_items_sold')
    list_filter = ('month',)
    search_fields = ('month',)
    readonly_fields = ('created_at', 'updated_at', 'month_name')
    ordering = ('-month',)


@admin.register(LowStockAlert)
class LowStockAlertAdmin(admin.ModelAdmin):
    list_display = ('product', 'current_stock', 'threshold',
                    'severity', 'status', 'created_at')
    list_filter = ('severity', 'status', 'created_at')
    search_fields = ('product__name', 'product__sku')
    readonly_fields = ('created_at', 'updated_at',
                       'acknowledged_at', 'resolved_at')
    fieldsets = (
        ('Alert Details', {
            'fields': ('product', 'current_stock', 'threshold', 'severity')
        }),
        ('Status', {
            'fields': ('status', 'acknowledged_by', 'acknowledged_at', 'resolved_at')
        }),
        ('Notes', {
            'fields': ('notes',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )
