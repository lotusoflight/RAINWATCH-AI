
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "dataset" / "rainfall_ml_training_data.csv"

df = pd.read_csv(INPUT_FILE)

df["target_date"] = pd.to_datetime(df["target_date"])

# Sort all records by date
df = df.sort_values("target_date").reset_index(drop=True)

# Find chronological 80% cutoff
unique_dates = sorted(df["target_date"].unique())

cutoff_index = int(len(unique_dates) * 0.8)
cutoff_date = unique_dates[cutoff_index]

train_df = df[df["target_date"] < cutoff_date].copy()
test_df = df[df["target_date"] >= cutoff_date].copy()

print("\n===== CHRONOLOGICAL DATA SPLIT =====")

print("Total records:", len(df))
print("Unique dates:", len(unique_dates))
print("Cutoff date:", pd.Timestamp(cutoff_date).date())

print("\nTraining records:", len(train_df))
print("Training date range:",
      train_df["target_date"].min().date(),
      "to",
      train_df["target_date"].max().date())

print("\nTesting records:", len(test_df))
print("Testing date range:",
      test_df["target_date"].min().date(),
      "to",
      test_df["target_date"].max().date())

print("\nTraining stations:", train_df["station"].nunique())
print("Testing stations:", test_df["station"].nunique())

print("\n===== SPLIT COMPLETED =====")
