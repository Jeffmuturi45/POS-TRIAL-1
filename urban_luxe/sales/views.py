from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


@login_required
def pos_screen(request):
    """POS screen - only cashiers and admins can access"""
    if not request.user.is_cashier_or_admin:
        raise PermissionDenied("You don't have permission to access POS.")

    return render(request, 'sales/pos.html')


@login_required
def sales_list(request):
    """Sales list - only if user can view reports"""
    if not request.user.can_view_reports and not request.user.is_admin:
        raise PermissionDenied(
            "You don't have permission to view sales reports.")

    return render(request, 'sales/list.html')
