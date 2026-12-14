
from django.db import models


class RainfallAlert(models.Model):

    ALERT_LEVELS = [
        ('Low', 'Low'),
        ('Moderate', 'Moderate'),
        ('High', 'High'),
        ('Severe', 'Severe'),
    ]

    location = models.CharField(max_length=150)

    latitude = models.FloatField()
    longitude = models.FloatField()

    rainfall_mm = models.FloatField()

    alert_level = models.CharField(
        max_length=20,
        choices=ALERT_LEVELS
    )

    message = models.TextField()

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.location} - {self.alert_level}"
