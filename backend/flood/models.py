
from django.db import models


class FloodPrediction(models.Model):

    RISK_LEVELS = [
        ('Low', 'Low'),
        ('Medium', 'Medium'),
        ('High', 'High'),
        ('Severe', 'Severe'),
    ]

    location = models.CharField(max_length=150)

    latitude = models.FloatField()

    longitude = models.FloatField()

    rainfall_mm = models.FloatField()

    risk_level = models.CharField(
        max_length=20,
        choices=RISK_LEVELS,
        default='Low'
    )

    predicted_inundation_cm = models.FloatField(
        default=0
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.location} - {self.risk_level}"
