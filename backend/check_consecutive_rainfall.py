
import os
import django
from collections import defaultdict

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from rainfall.models import RainfallRecord

station_dates = defaultdict(list)

records = RainfallRecord.objects.filter(
    source="NWIC Manual"
).values("location", "date")

for record in records:
    station_dates[record["location"]].append(record["date"])

print("\n===== CONSECUTIVE DATE ANALYSIS =====")

total_pairs = 0

for station, dates in sorted(station_dates.items()):

    dates = sorted(set(dates))

    consecutive_pairs = sum(
        1 for i in range(1, len(dates))
        if (dates[i] - dates[i - 1]).days == 1
    )

    total_pairs += consecutive_pairs

    print(f"{station}: {consecutive_pairs} consecutive date pairs")

print("\nTotal consecutive date pairs:", total_pairs)
print("===== ANALYSIS COMPLETED =====")
