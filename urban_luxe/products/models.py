from django.db import models
from django.utils.translation import gettext_lazy as _
import os
import uuid


def product_image_path(instance, filename):
    """Generate file path for product image"""
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4()}.{ext}"
    return os.path.join('products/', filename)


class Category(models.Model):
    """Product category model"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'
        ordering = ['name']


class Size(models.Model):
    """Shoe size model - dynamically managed"""
    SIZE_SYSTEM_CHOICES = [
        ('US', 'US Size'),
        ('UK', 'UK Size'),
        ('EU', 'European Size'),
        ('CM', 'Centimeters'),
    ]

    name = models.CharField(
        max_length=20, help_text="Display name (e.g., '8', '9.5', '42')")
    system = models.CharField(
        max_length=5, choices=SIZE_SYSTEM_CHOICES, default='US')
    value = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        help_text="Numeric value for sorting",
        default=0.00
    )
    order = models.IntegerField(
        default=0, help_text="Display order (smallest to largest)")
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.get_system_display()})"

    class Meta:
        verbose_name = 'Size'
        verbose_name_plural = 'Sizes'
        ordering = ['order', 'value']
        unique_together = ['name', 'system']


class Color(models.Model):
    """Color model with color picker support"""
    name = models.CharField(max_length=50, unique=True)
    hex_code = models.CharField(
        max_length=7, help_text="Hex color code (e.g., #FF0000)")
    rgb_r = models.IntegerField(
        default=0, blank=True, null=True, help_text="Red value (0-255)")
    rgb_g = models.IntegerField(
        default=0, blank=True, null=True, help_text="Green value (0-255)")
    rgb_b = models.IntegerField(
        default=0, blank=True, null=True, help_text="Blue value (0-255)")

    # Store for CSS
    css_class = models.CharField(
        max_length=50, blank=True, null=True, help_text="CSS class name for styling")

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        # Auto-generate RGB values from hex if not provided
        if self.hex_code and not all([self.rgb_r, self.rgb_g, self.rgb_b]):
            hex_color = self.hex_code.lstrip('#')
            if len(hex_color) == 6:
                self.rgb_r = int(hex_color[0:2], 16)
                self.rgb_g = int(hex_color[2:4], 16)
                self.rgb_b = int(hex_color[4:6], 16)

        # Auto-generate CSS class name
        if not self.css_class:
            self.css_class = f"color-{self.name.lower().replace(' ', '-')}"

        super().save(*args, **kwargs)

    @property
    def rgb(self):
        """Return RGB tuple"""
        return f"rgb({self.rgb_r}, {self.rgb_g}, {self.rgb_b})"

    @property
    def color_swatch(self):
        """Return HTML for color swatch"""
        return f'<span style="display: inline-block; width: 20px; height: 20px; background-color: {self.hex_code}; border: 1px solid #ccc; border-radius: 3px;"></span>'

    def __str__(self):
        return f"{self.name} ({self.hex_code})"

    class Meta:
        verbose_name = 'Color'
        verbose_name_plural = 'Colors'
        ordering = ['name']


class Brand(models.Model):
    """Brand model for shoes"""
    name = models.CharField(max_length=100, unique=True)
    logo = models.ImageField(upload_to='brands/logos/', blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    website = models.URLField(blank=True, null=True)

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Brand'
        verbose_name_plural = 'Brands'
        ordering = ['name']


class Material(models.Model):
    """Material model for shoes"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Material'
        verbose_name_plural = 'Materials'
        ordering = ['name']


class Product(models.Model):
    """Product model for shoes"""

    name = models.CharField(max_length=200)
    sku = models.CharField(max_length=50, unique=True,
                           help_text="Stock Keeping Unit")
    barcode = models.CharField(
        max_length=100, blank=True, null=True, help_text="Product barcode")

    # Foreign keys
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, blank=True)
    size = models.ForeignKey(
        Size, on_delete=models.SET_NULL, null=True, blank=True, help_text="Shoe size")
    color = models.ForeignKey(
        Color, on_delete=models.SET_NULL, null=True, blank=True)
    brand = models.ForeignKey(
        Brand, on_delete=models.SET_NULL, null=True, blank=True)
    material = models.ForeignKey(
        Material, on_delete=models.SET_NULL, null=True, blank=True)

    # Pricing
    buying_price = models.DecimalField(
        max_digits=10, decimal_places=2, default=0.00)
    selling_price = models.DecimalField(
        max_digits=10, decimal_places=2, default=0.00)

    # Stock management
    stock_quantity = models.IntegerField(default=0)
    low_stock_threshold = models.IntegerField(
        default=5, help_text="Alert when stock goes below this")

    # Product details
    description = models.TextField(blank=True, null=True)
    features = models.TextField(
        blank=True, null=True, help_text="Key features and specifications")
    weight = models.DecimalField(
        max_digits=6, decimal_places=2, blank=True, null=True, help_text="Weight in grams")
    dimensions = models.CharField(
        max_length=100, blank=True, null=True, help_text="Dimensions (L x W x H)")

    # Images
    image = models.ImageField(
        upload_to=product_image_path, blank=True, null=True)
    image_2 = models.ImageField(
        upload_to=product_image_path, blank=True, null=True)
    image_3 = models.ImageField(
        upload_to=product_image_path, blank=True, null=True)
    image_4 = models.ImageField(
        upload_to=product_image_path, blank=True, null=True)

    # Status
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='products_created')
    updated_by = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='products_updated')

    def __str__(self):
        size_str = f" - Size: {self.size.name}" if self.size else ""
        color_str = f" - Color: {self.color.name}" if self.color else ""
        return f"{self.name}{size_str}{color_str} (SKU: {self.sku})"

    @property
    def profit_margin(self):
        """Calculate profit margin"""
        if self.selling_price and self.buying_price:
            return self.selling_price - self.buying_price
        return 0

    @property
    def profit_percentage(self):
        """Calculate profit percentage"""
        if self.selling_price and self.buying_price and self.buying_price > 0:
            return ((self.selling_price - self.buying_price) / self.buying_price) * 100
        return 0

    @property
    def is_low_stock(self):
        """Check if stock is below threshold"""
        return self.stock_quantity <= self.low_stock_threshold

    @property
    def total_value(self):
        """Calculate total inventory value"""
        return self.stock_quantity * self.buying_price

    @property
    def display_name(self):
        """Return display name with size and color"""
        parts = [self.name]
        if self.size:
            parts.append(f"Size: {self.size.name}")
        if self.color:
            parts.append(f"Color: {self.color.name}")
        return " - ".join(parts)

    class Meta:
        verbose_name = 'Product'
        verbose_name_plural = 'Products'
        ordering = ['name', 'size__order']
        unique_together = ['name', 'size', 'color', 'brand']
