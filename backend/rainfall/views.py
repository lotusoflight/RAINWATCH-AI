from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from django.shortcuts import render

from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

import base64
from io import BytesIO

from .models import RainfallRecord
from .serializers import RainfallRecordSerializer

from flood.models import FloodPrediction
from flood.services import create_flood_prediction

from alerts.models import RainfallAlert


# Automatic Rainfall Alert Function
def create_rainfall_alert(record):

    rainfall = record.rainfall_mm

    if rainfall < 64.5:
        return

    elif rainfall <= 115.5:
        alert_level = 'High'

    else:
        alert_level = 'Severe'

    message = (
        f'{alert_level} rainfall alert for {record.location}. '
        f'Recorded rainfall: {rainfall} mm.'
    )

    alert, created = RainfallAlert.objects.get_or_create(
        location=record.location,
        latitude=record.latitude,
        longitude=record.longitude,
        rainfall_mm=rainfall,
        alert_level=alert_level,
        defaults={
            'message': message,
            'is_active': True,
        }
    )

    if not created and not alert.is_active:
        alert.is_active = True
        alert.message = message
        alert.save()


# Rainfall API
class RainfallListCreateView(generics.ListCreateAPIView):

    queryset = RainfallRecord.objects.all().order_by('-date')

    serializer_class = RainfallRecordSerializer

    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):

        record = serializer.save()

        # Create Automatic Rainfall Alert
        create_rainfall_alert(record)

        # Create Automatic Flood Prediction
        create_flood_prediction(record)


# Convert Matplotlib Chart to Base64
def get_chart():

    buffer = BytesIO()

    plt.savefig(
        buffer,
        format='png',
        bbox_inches='tight',
        dpi=100
    )

    buffer.seek(0)

    image_base64 = base64.b64encode(
        buffer.getvalue()
    ).decode('utf-8')

    buffer.close()
    plt.close()

    return image_base64


# Daily Rainfall Chart
def create_rainfall_chart():

    records = RainfallRecord.objects.exclude(
        source='NASA GPM IMERG v07'
    ).order_by('-date')[:30]

    records = list(records)[::-1]

    if not records:
        return None

    dates = [
        record.date.strftime('%d-%b')
        for record in records
    ]

    rainfall = [
        record.rainfall_mm
        for record in records
    ]

    plt.figure(figsize=(10, 4))

    plt.plot(
        dates,
        rainfall,
        marker='o',
        linewidth=2
    )

    plt.title('Daily Rainfall Analysis')
    plt.xlabel('Date')
    plt.ylabel('Rainfall (mm)')
    plt.xticks(rotation=45)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()

    chart = get_chart()

    return chart


# Alert Distribution Chart
def create_alert_chart():

    high_count = RainfallAlert.objects.filter(
        is_active=True,
        alert_level='High'
    ).count()

    severe_count = RainfallAlert.objects.filter(
        is_active=True,
        alert_level='Severe'
    ).count()

    if high_count == 0 and severe_count == 0:
        return None

    labels = ['High', 'Severe']
    values = [high_count, severe_count]

    plt.figure(figsize=(7, 4))

    plt.bar(
        labels,
        values,
        width=0.5
    )

    plt.title('Active Alert Distribution')
    plt.xlabel('Alert Level')
    plt.ylabel('Number of Alerts')
    plt.grid(axis='y', alpha=0.3)
    plt.tight_layout()

    chart = get_chart()

    return chart


# Home Page
def home_page(request):

    # Rainfall Records
    total_records = RainfallRecord.objects.count()

    total_stations = RainfallRecord.objects.values(
        'location'
    ).distinct().count()

    total_sources = RainfallRecord.objects.values(
        'source'
    ).distinct().count()

    latest_record = RainfallRecord.objects.order_by(
        '-date', '-created_at'
    ).first()

    recent_records = RainfallRecord.objects.order_by(
        '-date', '-created_at'
    )[:10]

    # NASA GPM Data
    gpm_records = RainfallRecord.objects.filter(
        source='NASA GPM IMERG v07'
    )

    gpm_count = gpm_records.count()

    gpm_latest = gpm_records.order_by(
        '-date'
    ).first()

    # Flood Records
    total_flood_records = FloodPrediction.objects.count()

    flood_records = FloodPrediction.objects.order_by(
        '-created_at'
    )[:5]

    # Active Alerts
    active_alerts = RainfallAlert.objects.filter(
        is_active=True
    ).order_by('-created_at')

    total_active_alerts = active_alerts.count()

    total_high_alerts = active_alerts.filter(
        alert_level='High'
    ).count()

    total_severe_alerts = active_alerts.filter(
        alert_level='Severe'
    ).count()

    # Generate Dashboard Charts
    rainfall_chart = create_rainfall_chart()

    alert_chart = create_alert_chart()

    # Dashboard Context
    context = {

        'total_records': total_records,
        'total_stations': total_stations,
        'total_sources': total_sources,
        'latest_record': latest_record,
        'recent_records': recent_records,

        'gpm_count': gpm_count,
        'gpm_latest': gpm_latest,

        'total_flood_records': total_flood_records,
        'flood_records': flood_records,

        'total_active_alerts': total_active_alerts,
        'total_high_alerts': total_high_alerts,
        'total_severe_alerts': total_severe_alerts,
        'active_alerts': active_alerts[:5],

        'rainfall_chart': rainfall_chart,
        'alert_chart': alert_chart,
    }

    return render(request, 'home.html', context)


# Rainfall Monitoring Page
def rainfall_page(request):

    records = RainfallRecord.objects.all().order_by('-date')

    context = {
        'total_records': records.count(),

        'total_stations': records.values(
            'location'
        ).distinct().count(),

        'total_sources': records.values(
            'source'
        ).distinct().count(),

        'latest_record': records.first(),

        'recent_records': records[:20],
    }

    return render(request, 'rainfall_dashboard.html', context)


# NASA GPM Page
def gpm_page(request):

    gpm_records = RainfallRecord.objects.filter(
        source='NASA GPM IMERG v07'
    ).order_by('-date')

    context = {
        'gpm_count': gpm_records.count(),
        'gpm_latest': gpm_records.first(),
    }

    return render(request, 'gpm_dashboard.html', context)


# AI / ML Prediction Page
def prediction_page(request):

    model_file = (
        Path(__file__).resolve().parent
        / "ml_models"
        / "experimental_rainfall_model.joblib"
    )

    context = {
        'model_available': False,
        'error': None,
        'result': None,
        'stations': [],
        'training_records': 0,
    'months': [
       (1, 'January'),
       (2, 'February'),
       (3, 'March'),
       (4, 'April'),
       (5, 'May'),
       (6, 'June'),
       (7, 'July'),
       (8, 'August'),
       (9, 'September'),
       (10, 'October'),
       (11, 'November'),
       (12, 'December'),
  ],
    }

    try:
        if not model_file.exists():
            raise FileNotFoundError(
                "Experimental model file not found."
            )

        model_bundle = joblib.load(model_file)

        pipeline = model_bundle['pipeline']
        station_coordinates = model_bundle['station_coordinates']

        context['model_available'] = True
        context['stations'] = sorted(station_coordinates.keys())
        context['training_records'] = model_bundle['training_records']

        if request.method == 'POST':

            station = request.POST.get('station', '').strip()

            if station not in station_coordinates:
                raise ValueError("Please select a valid station.")

            def get_rainfall(field):
                value = float(request.POST.get(field, ''))

                if not np.isfinite(value) or value < 0 or value > 1000:
                    raise ValueError(
                        "Rainfall must be between 0 and 1000 mm."
                    )

                return value

            day1 = get_rainfall('day1_rainfall')
            day2 = get_rainfall('day2_rainfall')
            day3 = get_rainfall('day3_rainfall')

            month = int(request.POST.get('month', ''))

            if month < 1 or month > 12:
                raise ValueError("Please select a valid month.")

            latitude = station_coordinates[station]['latitude']
            longitude = station_coordinates[station]['longitude']

            input_data = pd.DataFrame([{
                'station': station,
                'latitude': latitude,
                'longitude': longitude,
                'day1_rainfall': day1,
                'day2_rainfall': day2,
                'day3_rainfall': day3,
                'month_sin': np.sin(2 * np.pi * month / 12),
                'month_cos': np.cos(2 * np.pi * month / 12),
                'recent_mean': np.mean([day1, day2, day3]),
                'recent_max': max(day1, day2, day3),
                'rainfall_change': day3 - day1,
            }])

            predicted_rainfall = float(
                pipeline.predict(input_data)[0]
            )

            predicted_rainfall = max(0, predicted_rainfall)

            if predicted_rainfall < 35:
                category = 'Low'
            elif predicted_rainfall < 64.5:
                category = 'Moderate'
            elif predicted_rainfall <= 115.5:
                category = 'High'
            else:
                category = 'Severe'

            context['result'] = {
                'station': station,
                'rainfall': round(predicted_rainfall, 2),
                'category': category,
            }

    except (ValueError, TypeError, KeyError) as exc:
        context['error'] = str(exc)

    except Exception:
        context['model_available'] = False
        context['error'] = (
            "The experimental model could not be loaded or used."
        )

    return render(request, 'prediction.html', context)

# Flood Prediction Page
def flood_page(request):

    flood_records = FloodPrediction.objects.all().order_by(
        '-created_at'
    )

    context = {
        'total_flood_records': flood_records.count(),

        'low_count': flood_records.filter(
            risk_level='Low'
        ).count(),

        'medium_count': flood_records.filter(
            risk_level='Medium'
        ).count(),

        'high_count': flood_records.filter(
            risk_level='High'
        ).count(),

        'severe_count': flood_records.filter(
            risk_level='Severe'
        ).count(),

        'flood_records': flood_records[:20],
    }

    return render(request, 'flood.html', context)


# Alerts Page
def alerts_page(request):

    active_alerts = RainfallAlert.objects.filter(
        is_active=True
    ).order_by('-created_at')

    context = {
        'total_active_alerts': active_alerts.count(),
        'active_alerts': active_alerts,
    }

    return render(request, 'alerts.html', context)


# About Page
def about_page(request):

    return render(request, 'about.html')
