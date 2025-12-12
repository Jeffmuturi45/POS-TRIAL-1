from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import ThemeSettings


@login_required
def theme_settings(request):
    theme = ThemeSettings.objects.filter(is_active=True).first()
    context = {
        'theme': theme,
    }
    return render(request, 'theme/settings.html', context)
