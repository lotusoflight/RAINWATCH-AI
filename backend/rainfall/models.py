
from django.db import models


class RainfallRecord(models.Model):

    location = models.CharField(max_length=150)

    latitude = models.FloatField()

    longitude = models.FloatField()

    date = models.DateField()

    rainfall_mm = models.FloatField()

    source = models.CharField(
        max_length=100,
        default="Manual"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.location} - {self.date}"
