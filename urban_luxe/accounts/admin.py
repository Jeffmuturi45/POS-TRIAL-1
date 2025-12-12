from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.translation import gettext_lazy as _
from .models import User  # Import User from models
from django.contrib import messages


class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name',
                    'role', 'is_active', 'date_joined', 'permissions_display')
    list_filter = ('role', 'is_active', 'is_staff', 'date_joined')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('-date_joined',)

    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        (_('Personal Info'), {'fields': (
            'first_name', 'last_name', 'email', 'avatar', 'phone_number', 'address')}),
        (_('Role & Permissions'), {
            'fields': ('role', 'is_active', 'is_staff', 'is_superuser',
                       'can_view_reports', 'can_manage_products', 'can_manage_stock',
                       'can_manage_users', 'can_view_analytics'),
            'description': _('Note: Admins automatically get all permissions.')
        }),
        (_('Important dates'), {'fields': ('last_login', 'date_joined')}),
        (_('Groups & Permissions'), {
            'fields': ('groups', 'user_permissions'),
            'classes': ('collapse',)
        }),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'password1', 'password2', 'role'),
        }),
        (_('Personal Info'), {
            'classes': ('wide',),
            'fields': ('first_name', 'last_name', 'email', 'avatar', 'phone_number', 'address'),
        }),
        (_('Permissions'), {
            'classes': ('wide',),
            'fields': ('is_active', 'is_staff', 'is_superuser',
                       'can_view_reports', 'can_manage_products', 'can_manage_stock',
                       'can_manage_users', 'can_view_analytics'),
        }),
    )

    def permissions_display(self, obj):
        """Display permissions as simple text"""
        if obj.is_admin:
            return "Full Access"

        permissions = []
        if obj.can_view_reports:
            permissions.append('Reports')
        if obj.can_manage_products:
            permissions.append('Products')
        if obj.can_manage_stock:
            permissions.append('Stock')
        if obj.can_manage_users:
            permissions.append('Users')
        if obj.can_view_analytics:
            permissions.append('Analytics')

        if not permissions:
            return "Basic Access"

        return ", ".join(permissions)

    permissions_display.short_description = 'Permissions'

    def get_readonly_fields(self, request, obj=None):
        """Make role read-only for non-superusers and for self"""
        readonly_fields = list(super().get_readonly_fields(request, obj))
        if obj and not request.user.is_superuser:
            readonly_fields.append('role')
        if obj == request.user:
            readonly_fields.append('role')
            readonly_fields.append('is_superuser')
        return readonly_fields

    def save_model(self, request, obj, form, change):
        """Set role-specific defaults when saving"""
        if obj.role == 'admin' and not obj.is_superuser:
            obj.is_superuser = True
            obj.is_staff = True
            # Give all permissions to admin
            obj.can_view_reports = True
            obj.can_manage_products = True
            obj.can_manage_stock = True
            obj.can_manage_users = True
            obj.can_view_analytics = True
            messages.info(
                request, f"User {obj.username} has been set as admin with full permissions.")
        elif obj.role == 'cashier':
            obj.is_superuser = False
            obj.is_staff = True  # Cashiers need staff status to access admin if needed
            messages.info(
                request, f"User {obj.username} has been set as cashier.")

        super().save_model(request, obj, form, change)

    def has_change_permission(self, request, obj=None):
        """Prevent cashiers from editing admins"""
        if obj and obj.is_superuser and not request.user.is_superuser:
            return False
        return super().has_change_permission(request, obj)

    def has_delete_permission(self, request, obj=None):
        """Prevent cashiers from deleting admins"""
        if obj and obj.is_superuser and not request.user.is_superuser:
            return False
        return super().has_delete_permission(request, obj)


# Register the User model with our custom admin
admin.site.register(User, CustomUserAdmin)
