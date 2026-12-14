
import os
import csv
import django

from pathlib import Path
from datetime import date
from django.db import transaction

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from rainfall.models import RainfallRecord


BASE_DIR = Path(__file__).resolve().parent

CSV_FILE = BASE_DIR / "dataset" / "NASA_GPM_Madurai_2025.csv"

LOCATION = "Madurai Region (GPM Area Average)"

new_records = 0
updated_records = 0

with open(CSV_FILE, "r", encoding="utf-8-sig", newline="") as file:

    lines = file.readlines()

    header_index = None

    for index, line in enumerate(lines):
        if line.strip().startswith("time,"):
            header_index = index
            break

    if header_index is None:
        raise ValueError("CSV header row 'time' not found.")

    csv_data = csv.DictReader(lines[header_index:])

    with transaction.atomic():

        for row in csv_data:

            date_value = row["time"].strip()
            rainfall_value = row[
                " mean_GPM_3IMERGDF_07_precipitation"
            ].strip()

            if not date_value or not rainfall_value:
                continue

            rainfall_date = date.fromisoformat(date_value[:10])
            rainfall_mm = float(rainfall_value)

            record, created = RainfallRecord.objects.update_or_create(
                location=LOCATION,
                date=rainfall_date,
                defaults={
                    "latitude": 9.95,
                    "longitude": 78.10,
                    "rainfall_mm": rainfall_mm,
                    "source": "NASA GPM IMERG v07",
                }
            )

            if created:
                new_records += 1
            else:
                updated_records += 1


print("\n===== NASA GPM IMPORT COMPLETED =====")
print("New records:", new_records)
print("Updated records:", updated_records)
print("Total processed:", new_records + updated_records)
print("Source: NASA GPM IMERG v07")
print("Location:", LOCATION)
print("====================================")
