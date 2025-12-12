from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Size, Color, Brand, Material, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'description', 'created_at')
    search_fields = ('name', 'description')
    ordering = ('name',)


@admin.register(Size)
class SizeAdmin(admin.ModelAdmin):
    list_display = ('name', 'system', 'value',
                    'order', 'is_active', 'created_at')
    list_filter = ('system', 'is_active')
    search_fields = ('name',)
    ordering = ('order', 'value')
    list_editable = ('order', 'is_active')


@admin.register(Color)
class ColorAdmin(admin.ModelAdmin):
    list_display = ('name', 'color_swatch_display',
                    'hex_code', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('name', 'hex_code')
    ordering = ('name',)

    def color_swatch_display(self, obj):
        return format_html(
            '<span style="display: inline-block; width: 20px; height: 20px; background-color: {}; border: 1px solid #ccc; border-radius: 3px;"></span>',
            obj.hex_code
        )
    color_swatch_display.short_description = 'Color'
    color_swatch_display.admin_order_field = 'name'


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ('name', 'website', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('name', 'description')
    ordering = ('name',)


@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('name', 'description')
    ordering = ('name',)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'sku', 'category', 'size', 'color', 'selling_price',
                    'stock_quantity', 'is_active', 'is_featured', 'is_low_stock')
    list_filter = ('category', 'size', 'color',
                   'brand', 'is_active', 'is_featured')
    search_fields = ('name', 'sku', 'barcode', 'description')
    readonly_fields = ('created_at', 'updated_at', 'profit_margin',
                       'profit_percentage', 'total_value', 'display_name')
    list_editable = ('selling_price', 'stock_quantity',
                     'is_active', 'is_featured')

    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'sku', 'barcode', 'category', 'description', 'features')
        }),
        ('Specifications', {
            'fields': ('size', 'color', 'brand', 'material', 'weight', 'dimensions')
        }),
        ('Pricing', {
            'fields': ('buying_price', 'selling_price')
        }),
        ('Stock Management', {
            'fields': ('stock_quantity', 'low_stock_threshold')
        }),
        ('Images', {
            'fields': ('image', 'image_2', 'image_3', 'image_4')
        }),
        ('Status', {
            'fields': ('is_active', 'is_featured')
        }),
        ('Metadata', {
            'fields': ('created_by', 'updated_by', 'created_at', 'updated_at')
        }),
        ('Calculated Fields', {
            'fields': ('profit_margin', 'profit_percentage', 'total_value', 'display_name'),
            'classes': ('collapse',)
        }),
    )

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        """Filter foreign key choices"""
        if db_field.name == "size":
            kwargs["queryset"] = Size.objects.filter(
                is_active=True).order_by('order', 'value')
        elif db_field.name == "color":
            kwargs["queryset"] = Color.objects.filter(
                is_active=True).order_by('name')
        elif db_field.name == "brand":
            kwargs["queryset"] = Brand.objects.filter(
                is_active=True).order_by('name')
        elif db_field.name == "material":
            kwargs["queryset"] = Material.objects.filter(
                is_active=True).order_by('name')
        elif db_field.name == "category":
            kwargs["queryset"] = Category.objects.all().order_by('name')

        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        """Filter foreign key choices"""
        if db_field.name == "size":
            kwargs["queryset"] = Size.objects.filter(
                is_active=True).order_by('order', 'value')
        elif db_field.name == "color":
            kwargs["queryset"] = Color.objects.filter(
                is_active=True).order_by('name')
        elif db_field.name == "brand":
            kwargs["queryset"] = Brand.objects.filter(
                is_active=True).order_by('name')
        elif db_field.name == "material":
            kwargs["queryset"] = Material.objects.filter(
                is_active=True).order_by('name')
        elif db_field.name == "category":
            kwargs["queryset"] = Category.objects.all().order_by('name')

        return super().formfield_for_foreignkey(db_field, request, **kwargs)
