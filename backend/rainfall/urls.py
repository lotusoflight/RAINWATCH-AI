from django.urls import path

from .views import (
    RainfallListCreateView,
    rainfall_page,
    gpm_page,
    prediction_page,
    flood_page,
    alerts_page,
)

urlpatterns = [
    path('', RainfallListCreateView.as_view(), name='rainfall-list-create'),

    path('dashboard/', gpm_page, name='gpm-dashboard'),

    path('monitoring/', rainfall_page, name='rainfall-page'),

    path('gpm/', gpm_page, name='gpm-page'),

    path('prediction/', prediction_page, name='prediction-page'),

    path('flood/', flood_page, name='flood-page'),

    path('alerts/', alerts_page, name='alerts-page'),
]