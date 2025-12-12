from django.core.exceptions import PermissionDenied
from django.contrib.auth.mixins import UserPassesTestMixin
from django.shortcuts import redirect


class AdminRequiredMixin(UserPassesTestMixin):
    """Mixin to require admin role"""

    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.is_admin

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            raise PermissionDenied(
                "You don't have permission to access this page.")
        return redirect('login')


class CashierOrAdminRequiredMixin(UserPassesTestMixin):
    """Mixin to require either cashier or admin role"""

    def test_func(self):
        return self.request.user.is_authenticated and (self.request.user.is_admin or self.request.user.is_cashier)

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            raise PermissionDenied(
                "You don't have permission to access this page.")
        return redirect('login')


class PermissionRequiredMixin:
    """Mixin to check specific permissions"""
    permission_required = None

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')

        if self.permission_required:
            # Check if user has the specific permission
            permission_method = getattr(
                self.request.user, self.permission_required, False)
            if not permission_method:
                raise PermissionDenied(
                    f"You don't have '{self.permission_required}' permission.")

        return super().dispatch(request, *args, **kwargs)
