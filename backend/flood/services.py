
from .models import FloodPrediction


def calculate_flood_risk(rainfall_mm):

    if rainfall_mm < 35:
        risk_level = 'Low'
        inundation_cm = 0

    elif rainfall_mm < 64.5:
        risk_level = 'Medium'
        inundation_cm = 5

    elif rainfall_mm <= 115.5:
        risk_level = 'High'
        inundation_cm = 15

    else:
        risk_level = 'Severe'
        inundation_cm = 30

    return risk_level, inundation_cm


def create_flood_prediction(record):

    risk_level, inundation_cm = calculate_flood_risk(
        record.rainfall_mm
    )

    flood_prediction = FloodPrediction.objects.create(
        location=record.location,
        latitude=record.latitude,
        longitude=record.longitude,
        rainfall_mm=record.rainfall_mm,
        risk_level=risk_level,
        predicted_inundation_cm=inundation_cm
    )

    return flood_prediction
