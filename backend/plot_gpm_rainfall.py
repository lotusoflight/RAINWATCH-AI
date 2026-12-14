import os
import django
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from rainfall.models import RainfallRecord

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "dataset"

records = RainfallRecord.objects.filter(
    source="NASA GPM IMERG v07",
    location="Madurai Region (GPM Area Average)"
).order_by("date")

data = pd.DataFrame(records.values("date", "rainfall_mm"))

if data.empty:
    print("No NASA GPM rainfall records found.")

else:
    data["date"] = pd.to_datetime(data["date"])
    data = data.sort_values("date")

    # 7-day moving average
    data["moving_average"] = (
        data["rainfall_mm"].rolling(window=7).mean()
    )

    # Daily rainfall graph
    plt.figure(figsize=(14, 6))
    plt.plot(data["date"], data["rainfall_mm"],
             label="Daily GPM Rainfall")
    plt.plot(data["date"], data["moving_average"],
             label="7-Day Moving Average")

    plt.title("NASA GPM Daily Rainfall - Madurai")
    plt.xlabel("Date")
    plt.ylabel("Rainfall (mm/day)")
    plt.legend()
    plt.grid(True)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "GPM_Daily_Rainfall.png", dpi=300)
    plt.close()

    # Monthly average rainfall
    data["month"] = data["date"].dt.strftime("%B")

    monthly = data.groupby("month", sort=False)["rainfall_mm"].mean()

    plt.figure(figsize=(10, 5))
    monthly.plot(kind="bar")
    plt.title("Monthly Average NASA GPM Rainfall - Madurai")
    plt.xlabel("Month")
    plt.ylabel("Average Rainfall (mm/day)")
    plt.grid(axis="y")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "GPM_Monthly_Average.png", dpi=300)
    plt.close()

    # Maximum rainfall day
    max_row = data.loc[data["rainfall_mm"].idxmax()]

    print("\n===== NASA GPM RAINFALL ANALYSIS =====")
    print("Total records:", len(data))
    print("Maximum rainfall:", round(max_row["rainfall_mm"], 3), "mm/day")
    print("Maximum rainfall date:", max_row["date"].date())

    print("\nMonthly Average Rainfall:")
    print(monthly.round(3))

    print("\nGraphs saved successfully!")
    print("Daily graph: GPM_Daily_Rainfall.png")
    print("Monthly graph: GPM_Monthly_Average.png")