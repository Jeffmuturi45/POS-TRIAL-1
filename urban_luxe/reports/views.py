from django.shortcuts import render
from django.contrib.auth.decorators import login_required


@login_required
def dashboard_reports(request):
    return render(request, 'reports/dashboard.html')


@login_required
def daily_report(request):
    return render(request, 'reports/daily.html')
