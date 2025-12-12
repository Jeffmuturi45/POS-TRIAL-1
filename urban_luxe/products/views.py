from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Q
from .models import Product, Category, Size, Color, Brand, Material
from .forms import ProductForm, ProductFilterForm
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.core.exceptions import PermissionDenied


def is_admin(user):
    return user.is_authenticated and user.is_admin


def can_manage_products(user):
    return user.is_authenticated and (user.is_admin or user.can_manage_products)


@login_required
@user_passes_test(can_manage_products, login_url='cashier_dashboard')
@login_required
def product_list(request):
    """List all products with filtering"""
    # Check if user has permission to view products
    if not request.user.can_manage_products and not request.user.is_admin:
        raise PermissionDenied("You don't have permission to view products.")

    form = ProductFilterForm(request.GET)

    # Apply filters
    if form.is_valid():
        category = form.cleaned_data.get('category')
        size = form.cleaned_data.get('size')
        color = form.cleaned_data.get('color')
        brand = form.cleaned_data.get('brand')
        min_price = form.cleaned_data.get('min_price')
        max_price = form.cleaned_data.get('max_price')
        search = form.cleaned_data.get('search')

        if category:
            products = products.filter(category=category)
        if size:
            products = products.filter(size=size)
        if color:
            products = products.filter(color=color)
        if brand:
            products = products.filter(brand=brand)
        if min_price:
            products = products.filter(selling_price__gte=min_price)
        if max_price:
            products = products.filter(selling_price__lte=max_price)
        if search:
            products = products.filter(
                Q(name__icontains=search) |
                Q(sku__icontains=search) |
                Q(barcode__icontains=search) |
                Q(description__icontains=search)
            )

    # Pagination
    paginator = Paginator(products, 20)  # 20 products per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Get filter counts
    categories = Category.objects.all()
    sizes = Size.objects.filter(is_active=True)
    colors = Color.objects.filter(is_active=True)
    brands = Brand.objects.filter(is_active=True)

    context = {
        'products': page_obj,
        'form': form,
        'categories': categories,
        'sizes': sizes,
        'colors': colors,
        'brands': brands,
        'total_products': products.count(),
        'is_admin': request.user.is_admin,
    }

    return render(request, 'products/list.html', context)


@login_required
@user_passes_test(can_manage_products, login_url='cashier_dashboard')
def product_detail(request, pk):
    """View product details"""
    product = get_object_or_404(Product, pk=pk)

    context = {
        'product': product,
        'is_admin': request.user.is_admin,
    }
    return render(request, 'products/detail.html', context)


@login_required
@user_passes_test(is_admin, login_url='cashier_dashboard')
def product_create(request):
    """Create a new product"""
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.created_by = request.user
            product.updated_by = request.user
            product.save()
            messages.success(
                request, f'Product "{product.name}" created successfully!')
            return redirect('product_detail', pk=product.pk)
    else:
        form = ProductForm()

    context = {
        'form': form,
        'title': 'Add New Product',
        'is_admin': request.user.is_admin,
    }
    return render(request, 'products/form.html', context)


@login_required
@user_passes_test(can_manage_products, login_url='cashier_dashboard')
def product_update(request, pk):
    """Update an existing product"""
    product = get_object_or_404(Product, pk=pk)

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            product = form.save(commit=False)
            product.updated_by = request.user
            product.save()
            messages.success(
                request, f'Product "{product.name}" updated successfully!')
            return redirect('product_detail', pk=product.pk)
    else:
        form = ProductForm(instance=product)

    context = {
        'form': form,
        'product': product,
        'title': f'Edit Product: {product.name}',
        'is_admin': request.user.is_admin,
    }
    return render(request, 'products/form.html', context)


@login_required
@user_passes_test(is_admin, login_url='cashier_dashboard')
def product_delete(request, pk):
    """Delete a product"""
    product = get_object_or_404(Product, pk=pk)

    if request.method == 'POST':
        product_name = product.name
        product.delete()
        messages.success(
            request, f'Product "{product_name}" deleted successfully!')
        return redirect('product_list')

    context = {
        'product': product,
        'is_admin': request.user.is_admin,
    }
    return render(request, 'products/confirm_delete.html', context)


@login_required
@user_passes_test(can_manage_products, login_url='cashier_dashboard')
def get_sizes_json(request):
    """Get sizes as JSON for AJAX requests"""
    sizes = Size.objects.filter(is_active=True).order_by('order', 'value')
    data = [
        {
            'id': size.id,
            'name': f"{size.name} ({size.get_system_display()})",
            'value': str(size.value),
            'system': size.system,
        }
        for size in sizes
    ]
    return JsonResponse(data, safe=False)


@login_required
@user_passes_test(can_manage_products, login_url='cashier_dashboard')
def get_colors_json(request):
    """Get colors as JSON for AJAX requests"""
    colors = Color.objects.filter(is_active=True).order_by('name')
    data = [
        {
            'id': color.id,
            'name': color.name,
            'hex_code': color.hex_code,
            'rgb': color.rgb,
        }
        for color in colors
    ]
    return JsonResponse(data, safe=False)


@login_required
@user_passes_test(is_admin, login_url='cashier_dashboard')
def bulk_import_view(request):
    """Bulk import products from Excel"""
    if request.method == 'POST':
        # Handle bulk import
        messages.info(
            request, 'Bulk import feature will be implemented in next phase.')
        return redirect('product_list')

    context = {
        'is_admin': request.user.is_admin,
    }
    return render(request, 'products/bulk_import.html', context)
