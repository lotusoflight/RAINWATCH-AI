
from django.urls import path

from .views import (
    rainfall_alert_list,
    generate_rainfall_alerts,
)

urlpatterns = [

    # GET - View Active Alerts
    path(
        '',
        rainfall_alert_list,
        name='rainfall-alert-list'
    ),

    # POST - Generate Alerts
    path(
        'generate/',
        generate_rainfall_alerts,
        name='generate-rainfall-alerts'
    ),
]
