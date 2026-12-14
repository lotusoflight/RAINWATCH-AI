
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
FILE = BASE_DIR / "dataset" / "rainfall_ml_training_data.csv"

df = pd.read_csv(FILE)

print("\n===== MONTH-WISE RAINFALL ANALYSIS =====")

monthly = df.groupby("month").agg(
    records=("target_rainfall", "count"),
    average_rainfall=("target_rainfall", "mean"),
    minimum_rainfall=("target_rainfall", "min"),
    maximum_rainfall=("target_rainfall", "max"),
    median_rainfall=("target_rainfall", "median")
)

print(monthly.round(2).to_string())

print("\n===== RAINFALL CATEGORY COUNTS =====")

df["rainfall_category"] = pd.cut(
    df["target_rainfall"],
    bins=[-1, 2.5, 15, 50, float("inf")],
    labels=["Very Low", "Low", "Moderate", "Heavy"]
)

print(df["rainfall_category"].value_counts().to_string())

print("\n===== ANALYSIS COMPLETED =====")
