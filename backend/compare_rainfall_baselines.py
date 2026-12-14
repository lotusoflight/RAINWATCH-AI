
import pandas as pd
import numpy as np

from pathlib import Path
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

BASE_DIR = Path(__file__).resolve().parent
FILE = BASE_DIR / "dataset" / "rainfall_ml_training_data.csv"

df = pd.read_csv(FILE)
df["target_date"] = pd.to_datetime(df["target_date"])

unique_dates = sorted(df["target_date"].unique())
cutoff = unique_dates[int(len(unique_dates) * 0.8)]

train = df[df["target_date"] < cutoff].copy()
test = df[df["target_date"] >= cutoff].copy()

# Baseline 1: Overall training mean
overall_mean = train["target_rainfall"].mean()
test["overall_prediction"] = overall_mean

# Baseline 2: Station-wise training mean
station_means = train.groupby("station")["target_rainfall"].mean()

test["station_prediction"] = (
    test["station"].map(station_means).fillna(overall_mean)
)

# Baseline 3: Station + Month training mean
station_month_means = train.groupby(
    ["station", "month"]
)["target_rainfall"].mean()

test["station_month_prediction"] = [
    station_month_means.get((station, month), station_means.get(station, overall_mean))
    for station, month in zip(test["station"], test["month"])
]

# Compare results
predictions = {
    "Overall Mean": test["overall_prediction"],
    "Station Mean": test["station_prediction"],
    "Station + Month Mean": test["station_month_prediction"],
}

print("\n===== BASELINE COMPARISON =====")

for name, predicted in predictions.items():

    mae = mean_absolute_error(test["target_rainfall"], predicted)
    rmse = np.sqrt(mean_squared_error(test["target_rainfall"], predicted))
    r2 = r2_score(test["target_rainfall"], predicted)

    print(f"\n{name}")
    print("MAE:", round(mae, 3))
    print("RMSE:", round(rmse, 3))
    print("R2:", round(r2, 3))

print("\n===== COMPARISON COMPLETED =====")
