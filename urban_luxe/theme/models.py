from django.db import models
from django.utils.translation import gettext_lazy as _
import json


class ThemeSettings(models.Model):
    """Theme customization settings for the POS system"""

    THEME_CHOICES = [
        ('light', 'Light Mode'),
        ('dark', 'Dark Mode'),
        ('auto', 'Auto (System)'),
    ]

    SIDEBAR_STYLE_CHOICES = [
        ('default', 'Default'),
        ('compact', 'Compact'),
        ('expanded', 'Expanded'),
    ]

    # Theme basics
    site_name = models.CharField(max_length=100, default='URBAN LUXE POS')
    logo = models.ImageField(upload_to='theme/logo/', blank=True, null=True)
    favicon = models.ImageField(
        upload_to='theme/favicon/', blank=True, null=True)

    # Theme mode
    theme_mode = models.CharField(
        max_length=10, choices=THEME_CHOICES, default='light')

    # Colors
    primary_color = models.CharField(
        max_length=7, default='#3B82F6')  # Blue-600
    secondary_color = models.CharField(
        max_length=7, default='#10B981')  # Emerald-500
    success_color = models.CharField(max_length=7, default='#10B981')
    danger_color = models.CharField(max_length=7, default='#EF4444')
    warning_color = models.CharField(max_length=7, default='#F59E0B')
    info_color = models.CharField(max_length=7, default='#3B82F6')

    # Sidebar
    sidebar_background = models.CharField(
        max_length=7, default='#1F2937')  # Gray-800
    sidebar_text_color = models.CharField(
        max_length=7, default='#F9FAFB')  # Gray-50
    sidebar_style = models.CharField(
        max_length=20, choices=SIDEBAR_STYLE_CHOICES, default='default')

    # Header
    header_background = models.CharField(max_length=7, default='#FFFFFF')
    header_text_color = models.CharField(max_length=7, default='#111827')

    # Typography
    font_family = models.CharField(
        max_length=100, default='Inter, system-ui, sans-serif')
    font_size_base = models.CharField(max_length=10, default='16px')
    heading_font_family = models.CharField(
        max_length=100, default='Inter, system-ui, sans-serif')

    # UI Elements
    border_radius = models.CharField(max_length=10, default='0.375rem')
    box_shadow = models.CharField(
        max_length=100, default='0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px 0 rgba(0, 0, 0, 0.06)')

    # Custom CSS (advanced users)
    custom_css = models.TextField(blank=True, null=True)

    # Status
    is_active = models.BooleanField(default=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL, null=True, related_name='themes_created')
    updated_by = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL, null=True, related_name='themes_updated')

    def __str__(self):
        return f"Theme Settings - {self.site_name}"

    @property
    def theme_variables(self):
        """Return theme variables as dictionary"""
        return {
            'primary_color': self.primary_color,
            'secondary_color': self.secondary_color,
            'success_color': self.success_color,
            'danger_color': self.danger_color,
            'warning_color': self.warning_color,
            'info_color': self.info_color,
            'sidebar_background': self.sidebar_background,
            'sidebar_text_color': self.sidebar_text_color,
            'header_background': self.header_background,
            'header_text_color': self.header_text_color,
            'font_family': self.font_family,
            'heading_font_family': self.heading_font_family,
            'border_radius': self.border_radius,
            'box_shadow': self.box_shadow,
            'theme_mode': self.theme_mode,
            'sidebar_style': self.sidebar_style,
        }

    def save(self, *args, **kwargs):
        # Ensure only one active theme at a time
        if self.is_active:
            ThemeSettings.objects.filter(is_active=True).exclude(
                pk=self.pk).update(is_active=False)
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = 'Theme Settings'
        verbose_name_plural = 'Theme Settings'
        ordering = ['-is_active', '-updated_at']
