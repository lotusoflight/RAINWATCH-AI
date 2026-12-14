
import os
import csv
import django

from pathlib import Path
from datetime import datetime
from django.db import transaction

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from rainfall.models import RainfallRecord

BASE_DIR = Path(__file__).resolve().parent
CSV_FILE = BASE_DIR / "dataset" / "Madurai_NWIC_Manual_Rainfall_Clean.csv"

new_records = 0
updated_records = 0

with open(CSV_FILE, "r", encoding="utf-8-sig", newline="") as file:

    reader = csv.DictReader(file)

    with transaction.atomic():

        for row in reader:

            station = row["station"].strip()
            rain_date = datetime.strptime(
                row["date"], "%Y-%m-%d"
            ).date()

            rainfall, created = RainfallRecord.objects.update_or_create(
                location=station,
                date=rain_date,
                defaults={
                    "latitude": float(row["latitude"]),
                    "longitude": float(row["longitude"]),
                    "rainfall_mm": float(row["rainfall_mm"]),
                    "source": "NWIC Manual",
                }
            )

            if created:
                new_records += 1
            else:
                updated_records += 1

print("NWIC Historical Rainfall Import Completed!")
print("New records:", new_records)
print("Updated records:", updated_records)
print("Total processed:", new_records + updated_records)
