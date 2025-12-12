from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from .models import User
from django.utils import timezone  # Add this import
from django.db import models
from .forms import CustomUserCreationForm
from django.db.models import Q


def is_admin(user):
    """Check if user is admin"""
    return user.is_authenticated and user.is_admin


def is_cashier_or_admin(user):
    """Check if user is cashier or admin"""
    return user.is_authenticated and (user.is_admin or user.is_cashier)


def login_view(request):
    """Login view that checks user role"""
    if request.user.is_authenticated:
        # Redirect based on role
        if request.user.is_admin:
            return redirect('admin_dashboard')
        else:
            return redirect('cashier_dashboard')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                if user.is_active:
                    login(request, user)
                    messages.success(
                        request, f'Welcome back, {user.username}!')

                    # Redirect based on role
                    if user.is_admin:
                        return redirect('admin_dashboard')
                    else:
                        return redirect('cashier_dashboard')
                else:
                    messages.error(request, 'Your account is disabled.')
            else:
                messages.error(request, 'Invalid username or password.')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()

    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    """Logout view"""
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('login')


@login_required
@user_passes_test(is_admin, login_url='cashier_dashboard')
def admin_dashboard(request):
    """Admin dashboard - only accessible by admins"""
    from products.models import Product, Category
    from sales.models import Sale

    total_users = User.objects.count()
    cashier_count = User.objects.filter(role='cashier', is_active=True).count()
    admin_count = User.objects.filter(role='admin', is_active=True).count()
    product_count = Product.objects.count()
    category_count = Category.objects.count()
    total_sales = Sale.objects.count()

    # Get today's sales
    today = timezone.now().date()
    today_sales = Sale.objects.filter(
        created_at__date=today, payment_status='completed')
    today_total = today_sales.aggregate(
        total=models.Sum('total_amount'))['total'] or 0

    # Get recent sales
    recent_sales = Sale.objects.all().select_related(
        'cashier').order_by('-created_at')[:5]

    # Get low stock products
    low_stock_products = Product.objects.filter(
        stock_quantity__lte=models.F('low_stock_threshold'),
        is_active=True
    )[:5]

    context = {
        'user': request.user,
        'is_admin': True,
        'total_users': total_users,
        'cashier_count': cashier_count,
        'admin_count': admin_count,
        'product_count': product_count,
        'category_count': category_count,
        'total_sales': total_sales,
        'today_total': today_total,
        'recent_sales': recent_sales,
        'low_stock_products': low_stock_products,
    }
    return render(request, 'accounts/admin_dashboard.html', context)


@login_required
@user_passes_test(is_cashier_or_admin, login_url='login')
def cashier_dashboard(request):
    """Cashier dashboard - accessible by both cashiers and admins"""
    from products.models import Product
    from sales.models import Sale

    user = request.user

    # Get today's sales for this cashier
    today = timezone.now().date()
    today_sales = Sale.objects.filter(
        cashier=user,
        created_at__date=today,
        payment_status='completed'
    )

    # Calculate today's stats
    today_total = today_sales.aggregate(
        total=models.Sum('total_amount'))['total'] or 0
    today_count = today_sales.count()

    # Get product count (if permission)
    product_count = 0
    if user.can_manage_products or user.is_admin:
        product_count = Product.objects.filter(is_active=True).count()

    # Get low stock products (if cashier can view)
    low_stock_products = []
    if user.can_manage_stock or user.is_admin:
        low_stock_products = Product.objects.filter(
            stock_quantity__lte=models.F('low_stock_threshold'),
            is_active=True
        )[:5]

    context = {
        'user': user,
        'is_admin': user.is_admin,
        'today_total': today_total,
        'today_count': today_count,
        'product_count': product_count,
        'low_stock_products': low_stock_products,
        'can_view_reports': user.can_view_reports or user.is_admin,
        'can_manage_products': user.can_manage_products or user.is_admin,
        'can_manage_stock': user.can_manage_stock or user.is_admin,
        'can_manage_users': user.can_manage_users or user.is_admin,
        'can_view_analytics': user.can_view_analytics or user.is_admin,
    }
    return render(request, 'accounts/cashier_dashboard.html', context)


@login_required
def profile_view(request):
    """Profile view for all users"""
    if request.method == 'POST':
        # Handle profile update
        user = request.user
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.email = request.POST.get('email', user.email)
        user.phone_number = request.POST.get('phone_number', user.phone_number)
        user.address = request.POST.get('address', user.address)

        # Handle avatar upload
        if 'avatar' in request.FILES:
            user.avatar = request.FILES['avatar']

        user.save()
        messages.success(request, 'Profile updated successfully!')
        return redirect('profile')

    return render(request, 'accounts/profile.html', {'user': request.user})

# Cashier Management Views (Admin only)


class CashierListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    """List all cashiers - Admin only"""
    model = User
    template_name = 'accounts/cashier_list.html'
    context_object_name = 'cashiers'

    def test_func(self):
        return self.request.user.is_admin

    def get_queryset(self):
        return User.objects.filter(role='cashier').order_by('-date_joined')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_admin'] = self.request.user.is_admin
        return context


class CashierCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    """Create new cashier - Admin only"""
    model = User
    form_class = CustomUserCreationForm
    template_name = 'accounts/cashier_form.html'
    success_url = reverse_lazy('cashier_list')

    def test_func(self):
        return self.request.user.is_admin

    def form_valid(self, form):
        form.instance.role = 'cashier'
        form.instance.is_staff = True
        messages.success(
            self.request, f'Cashier "{form.instance.username}" created successfully!')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Create New Cashier'
        context['is_admin'] = self.request.user.is_admin
        return context

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['initial'] = {'role': 'cashier'}
        return kwargs


class CashierUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """Update cashier - Admin only"""
    model = User
    form_class = CustomUserCreationForm
    template_name = 'accounts/cashier_form.html'
    success_url = reverse_lazy('cashier_list')

    def test_func(self):
        return self.request.user.is_admin

    def form_valid(self, form):
        messages.success(
            self.request, f'Cashier "{form.instance.username}" updated successfully!')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Edit Cashier: {self.object.username}'
        context['is_admin'] = self.request.user.is_admin
        return context


class CashierDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """Delete cashier - Admin only"""
    model = User
    template_name = 'accounts/cashier_confirm_delete.html'
    success_url = reverse_lazy('cashier_list')

    def test_func(self):
        return self.request.user.is_admin

    def delete(self, request, *args, **kwargs):
        messages.success(
            request, f'Cashier "{self.get_object().username}" deleted successfully!')
        return super().delete(request, *args, **kwargs)


def permission_denied_view(request, exception=None):
    """Custom 403 handler"""
    return render(request, '403.html', status=403)
