from django.contrib import admin
from .models import ThemeSettings


@admin.register(ThemeSettings)
class ThemeSettingsAdmin(admin.ModelAdmin):
    list_display = ('site_name', 'theme_mode', 'primary_color',
                    'secondary_color', 'is_active', 'updated_at')
    list_filter = ('is_active', 'theme_mode', 'created_at')
    search_fields = ('site_name',)
    readonly_fields = ('created_at', 'updated_at', 'theme_variables')
    fieldsets = (
        ('Basic Information', {
            'fields': ('site_name', 'logo', 'favicon', 'is_active')
        }),
        ('Theme Mode', {
            'fields': ('theme_mode',)
        }),
        ('Color Scheme', {
            'fields': ('primary_color', 'secondary_color', 'success_color', 'danger_color', 'warning_color', 'info_color')
        }),
        ('Sidebar', {
            'fields': ('sidebar_background', 'sidebar_text_color', 'sidebar_style')
        }),
        ('Header', {
            'fields': ('header_background', 'header_text_color')
        }),
        ('Typography', {
            'fields': ('font_family', 'font_size_base', 'heading_font_family')
        }),
        ('UI Elements', {
            'fields': ('border_radius', 'box_shadow')
        }),
        ('Advanced', {
            'fields': ('custom_css',),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('created_by', 'updated_by', 'created_at', 'updated_at')
        }),
        ('Theme Variables', {
            'fields': ('theme_variables',),
            'classes': ('collapse',)
        }),
    )

    def save_model(self, request, obj, form, change):
        if not obj.pk:
            obj.created_by = request.user
        obj.updated_by = request.user
        super().save_model(request, obj, form, change)
