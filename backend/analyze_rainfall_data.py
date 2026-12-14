
import os
import django
from collections import defaultdict
from statistics import mean

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from rainfall.models import RainfallRecord

records = RainfallRecord.objects.filter(
    source="NWIC Manual"
).values("location", "date", "rainfall_mm")

station_data = defaultdict(list)

for record in records:
    station_data[record["location"]].append(record)

print("\n========== RAINFALL DATA ANALYSIS ==========")

total_records = 0
all_rainfall = []
all_dates = []

for station, data in sorted(station_data.items()):

    rainfall_values = [row["rainfall_mm"] for row in data]
    dates = sorted(set(row["date"] for row in data))

    total_records += len(data)
    all_rainfall.extend(rainfall_values)
    all_dates.extend(dates)

    date_range = (dates[-1] - dates[0]).days + 1
    dates_without_records = date_range - len(dates)

    print(f"\nStation: {station}")
    print(f"Records: {len(data)}")
    print(f"Date range: {dates[0]} to {dates[-1]}")
    print(f"Unique observation dates: {len(dates)}")
    print(f"Calendar dates without records: {dates_without_records}")
    print(f"Minimum rainfall: {min(rainfall_values):.2f} mm")
    print(f"Maximum rainfall: {max(rainfall_values):.2f} mm")
    print(f"Average rainfall: {mean(rainfall_values):.2f} mm")

print("\n========== OVERALL SUMMARY ==========")
print("Total records:", total_records)
print("Total stations:", len(station_data))
print("Overall minimum rainfall:", f"{min(all_rainfall):.2f} mm")
print("Overall maximum rainfall:", f"{max(all_rainfall):.2f} mm")
print("Overall average rainfall:", f"{mean(all_rainfall):.2f} mm")
print("First observation date:", min(all_dates))
print("Last observation date:", max(all_dates))

print("\n========== ANALYSIS COMPLETED ==========")
