
from django.http import JsonResponse
from django.views.decorators.http import require_POST, require_GET
from datetime import date

from rainfall.models import RainfallRecord
from .models import RainfallAlert


# GET - View All Active Rainfall Alerts
@require_GET
def rainfall_alert_list(request):

    alerts = RainfallAlert.objects.filter(
        is_active=True
    ).order_by('-created_at')

    alert_data = []

    for alert in alerts:

        alert_data.append({
            'id': alert.id,
            'location': alert.location,
            'latitude': alert.latitude,
            'longitude': alert.longitude,
            'rainfall_mm': alert.rainfall_mm,
            'alert_level': alert.alert_level,
            'message': alert.message,
            'is_active': alert.is_active,
            'created_at': alert.created_at.isoformat(),
        })

    return JsonResponse(alert_data, safe=False)


# POST - Generate Rainfall Alerts for a Selected Date
@require_POST
def generate_rainfall_alerts(request):

    selected_date = request.POST.get('date')

    if not selected_date:
        return JsonResponse({
            'error': 'Please provide a rainfall date.'
        }, status=400)

    try:
        selected_date = date.fromisoformat(selected_date)

    except ValueError:
        return JsonResponse({
            'error': 'Invalid date format. Use YYYY-MM-DD.'
        }, status=400)

    records = RainfallRecord.objects.filter(
        date=selected_date
    )

    created_count = 0
    existing_count = 0

    for record in records:

        rainfall = record.rainfall_mm

        if rainfall < 64.5:
            continue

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

        if created:
            created_count += 1

        else:
            if not alert.is_active:
                alert.is_active = True
                alert.message = message
                alert.save()

            existing_count += 1

    return JsonResponse({
        'date': selected_date.isoformat(),
        'records_checked': records.count(),
        'alerts_created': created_count,
        'existing_alerts': existing_count,
        'message': 'Rainfall alert generation completed.'
    })
