from django import forms
from .models import Product, Category, Size, Color, Brand, Material


class ProductForm(forms.ModelForm):
    """Form for creating/editing products"""

    class Meta:
        model = Product
        fields = [
            'name', 'sku', 'barcode', 'category', 'size', 'color', 'brand', 'material',
            'buying_price', 'selling_price', 'stock_quantity', 'low_stock_threshold',
            'description', 'features', 'weight', 'dimensions',
            'image', 'image_2', 'image_3', 'image_4',
            'is_active', 'is_featured'
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
            'features': forms.Textarea(attrs={'rows': 3}),
            'buying_price': forms.NumberInput(attrs={'step': '0.01'}),
            'selling_price': forms.NumberInput(attrs={'step': '0.01'}),
            'weight': forms.NumberInput(attrs={'step': '0.01'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Filter only active items for foreign keys
        self.fields['size'].queryset = Size.objects.filter(
            is_active=True).order_by('order', 'value')
        self.fields['color'].queryset = Color.objects.filter(
            is_active=True).order_by('name')
        self.fields['brand'].queryset = Brand.objects.filter(
            is_active=True).order_by('name')
        self.fields['material'].queryset = Material.objects.filter(
            is_active=True).order_by('name')
        self.fields['category'].queryset = Category.objects.all().order_by(
            'name')

        # Add CSS classes
        for field_name, field in self.fields.items():
            if field_name not in ['is_active', 'is_featured']:
                field.widget.attrs['class'] = 'form-input mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500'
            else:
                field.widget.attrs['class'] = 'form-checkbox h-4 w-4 text-indigo-600 transition duration-150 ease-in-out'


class ProductFilterForm(forms.Form):
    """Form for filtering products"""
    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        required=False,
        empty_label="All Categories",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    size = forms.ModelChoiceField(
        queryset=Size.objects.filter(is_active=True),
        required=False,
        empty_label="All Sizes",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    color = forms.ModelChoiceField(
        queryset=Color.objects.filter(is_active=True),
        required=False,
        empty_label="All Colors",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    brand = forms.ModelChoiceField(
        queryset=Brand.objects.filter(is_active=True),
        required=False,
        empty_label="All Brands",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    min_price = forms.DecimalField(
        required=False,
        widget=forms.NumberInput(
            attrs={'placeholder': 'Min Price', 'class': 'form-input'})
    )
    max_price = forms.DecimalField(
        required=False,
        widget=forms.NumberInput(
            attrs={'placeholder': 'Max Price', 'class': 'form-input'})
    )
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(
            attrs={'placeholder': 'Search products...', 'class': 'form-input'})
    )


class BulkProductImportForm(forms.Form):
    """Form for bulk product import"""
    excel_file = forms.FileField(
        label='Excel File',
        help_text='Upload an Excel file with product data. Download template for format.',
        widget=forms.FileInput(attrs={'class': 'form-input'})
    )
    update_existing = forms.BooleanField(
        required=False,
        initial=True,
        label='Update existing products',
        help_text='If checked, existing products will be updated. If unchecked, duplicates will be skipped.'
    )
