
import pandas as pd
from pathlib import Path

file_path = (
    Path(__file__).resolve().parent
    / "dataset"
    / "rainfall_ml_training_data.csv"
)

df = pd.read_csv(file_path)

print("\n===== ML DATASET VALIDATION =====")

print("\nShape:")
print(df.shape)

print("\nMissing values:")
print(df.isnull().sum())

print("\nDuplicate rows:")
print(df.duplicated().sum())

print("\nRainfall statistics:")
print(df["target_rainfall"].describe())

print("\nStation-wise rows:")
print(df["station"].value_counts())

print("\nDate range:")
print(df["target_date"].min(), "to", df["target_date"].max())

print("\n===== VALIDATION COMPLETED =====")
