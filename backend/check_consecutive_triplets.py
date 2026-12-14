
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

print("\n===== CONSECUTIVE 3-DAY ANALYSIS =====")

total_triplets = 0

for station, dates in sorted(station_dates.items()):

    dates = sorted(set(dates))

    triplets = sum(
        1 for i in range(2, len(dates))
        if (dates[i] - dates[i - 1]).days == 1
        and (dates[i - 1] - dates[i - 2]).days == 1
    )

    total_triplets += triplets

    print(f"{station}: {triplets} consecutive 3-day sequences")

print("\nTotal 3-day sequences:", total_triplets)
print("===== ANALYSIS COMPLETED =====")
