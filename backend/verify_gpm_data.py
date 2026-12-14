
import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from rainfall.models import RainfallRecord

records = RainfallRecord.objects.filter(
    source="NASA GPM IMERG v07"
).order_by("date")

print("\n===== NASA GPM DATA VERIFICATION =====")
print("Total records:", records.count())

print("\nFirst 5 records:")
for record in records[:5]:
    print(
        record.date,
        record.location,
        record.rainfall_mm,
        "mm/day"
    )

print("\nLast 5 records:")
for record in records.order_by("-date")[:5]:
    print(
        record.date,
        record.location,
        record.rainfall_mm,
        "mm/day"
    )

print("======================================")
