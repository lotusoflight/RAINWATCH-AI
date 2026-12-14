
import os
import django
import csv
from datetime import datetime

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from rainfall.models import RainfallRecord

CSV_FILE = os.path.join(
    os.path.dirname(__file__),
    'dataset',
    'Madurai_IMD_Rainfall_Clean.csv'
)

latitude = 9.9252
longitude = 78.1198

created_count = 0
updated_count = 0

with open(CSV_FILE, 'r', encoding='utf-8-sig', newline='') as file:
    reader = csv.DictReader(file)

    for row in reader:
        date_value = datetime.strptime(
            row['date'], '%Y-%m-%d'
        ).date()

        rainfall_value = float(row['daily_actual_mm'])

        existing = RainfallRecord.objects.filter(
            location='Madurai',
            date=date_value
        ).order_by('id').first()

        if existing:
            existing.latitude = latitude
            existing.longitude = longitude
            existing.rainfall_mm = rainfall_value
            existing.source = 'IMD'
            existing.save()
            updated_count += 1

        else:
            RainfallRecord.objects.create(
                location='Madurai',
                latitude=latitude,
                longitude=longitude,
                date=date_value,
                rainfall_mm=rainfall_value,
                source='IMD'
            )
            created_count += 1

print('Rainfall CSV import completed!')
print('New records:', created_count)
print('Updated records:', updated_count)
