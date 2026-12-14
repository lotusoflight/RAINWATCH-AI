from django.contrib import admin
from .models import RainfallAlert


@admin.register(RainfallAlert)
class RainfallAlertAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'location',
        'rainfall_mm',
        'alert_level',
        'is_active',
        'created_at',
    )

    list_filter = (
        'alert_level',
        'is_active',
        'created_at',
    )

    search_fields = (
        'location',
        'message',
    )

    ordering = ('-created_at',)