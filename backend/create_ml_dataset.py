
import os
import csv
import django

from pathlib import Path
from collections import defaultdict

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from rainfall.models import RainfallRecord

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_FILE = BASE_DIR / "dataset" / "rainfall_ml_training_data.csv"

station_data = defaultdict(list)

records = RainfallRecord.objects.filter(
    source="NWIC Manual"
).values(
    "location",
    "latitude",
    "longitude",
    "date",
    "rainfall_mm"
).order_by("location", "date")

for record in records:
    station_data[record["location"]].append(record)

training_rows = []

for station, data in station_data.items():

    data.sort(key=lambda row: row["date"])

    for i in range(3, len(data)):

        day1 = data[i - 3]
        day2 = data[i - 2]
        day3 = data[i - 1]
        day4 = data[i]

        if (
            (day2["date"] - day1["date"]).days == 1
            and (day3["date"] - day2["date"]).days == 1
            and (day4["date"] - day3["date"]).days == 1
        ):

            training_rows.append({
                "station": station,
                "latitude": day4["latitude"],
                "longitude": day4["longitude"],
                "day1_rainfall": day1["rainfall_mm"],
                "day2_rainfall": day2["rainfall_mm"],
                "day3_rainfall": day3["rainfall_mm"],
                "month": day4["date"].month,
                "target_date": day4["date"],
                "target_rainfall": day4["rainfall_mm"],
            })

fieldnames = [
    "station",
    "latitude",
    "longitude",
    "day1_rainfall",
    "day2_rainfall",
    "day3_rainfall",
    "month",
    "target_date",
    "target_rainfall",
]

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:

    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(training_rows)

print("\n===== ML DATASET CREATED =====")
print("Total training rows:", len(training_rows))
print("Output file:", OUTPUT_FILE)
print("===== COMPLETED =====")
