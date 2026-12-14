
import pandas as pd
import numpy as np

from pathlib import Path
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.dummy import DummyRegressor
from sklearn.metrics import mean_absolute_error, r2_score

BASE_DIR = Path(__file__).resolve().parent
FILE = BASE_DIR / "dataset" / "rainfall_ml_training_data.csv"

df = pd.read_csv(FILE)
df["target_date"] = pd.to_datetime(df["target_date"])

unique_dates = sorted(df["target_date"].unique())
cutoff = unique_dates[int(len(unique_dates) * 0.8)]

train = df[df["target_date"] < cutoff].copy()
test = df[df["target_date"] >= cutoff].copy()

features = [
    "station", "latitude", "longitude",
    "day1_rainfall", "day2_rainfall",
    "day3_rainfall", "month"
]

numeric = [
    "latitude", "longitude",
    "day1_rainfall", "day2_rainfall",
    "day3_rainfall", "month"
]

categorical = ["station"]

preprocessor = ColumnTransformer([
    ("num", Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ]), numeric),

    ("cat", OneHotEncoder(handle_unknown="ignore"), categorical)
])

model = Pipeline([
    ("preprocessor", preprocessor),
    ("model", LinearRegression())
])

model.fit(train[features], train["target_rainfall"])

predictions = np.maximum(model.predict(test[features]), 0)

test["predicted_rainfall"] = predictions
test["absolute_error"] = abs(
    test["target_rainfall"] - test["predicted_rainfall"]
)

# Training-mean benchmark
dummy = DummyRegressor(strategy="mean")
dummy.fit(train[features], train["target_rainfall"])
dummy_predictions = dummy.predict(test[features])

print("\n===== ERROR ANALYSIS =====")

print("Linear Regression MAE:",
      round(mean_absolute_error(
          test["target_rainfall"], predictions
      ), 3))

print("Training Mean Benchmark MAE:",
      round(mean_absolute_error(
          test["target_rainfall"], dummy_predictions
      ), 3))

print("Linear Regression R2:",
      round(r2_score(test["target_rainfall"], predictions), 3))

print("\n===== STATION-WISE MAE =====")

station_errors = test.groupby("station").agg(
    records=("absolute_error", "count"),
    MAE=("absolute_error", "mean")
).sort_values("MAE")

print(station_errors.round(3).to_string())

print("\n===== SAMPLE PREDICTIONS =====")

print(
    test[[
        "station",
        "target_date",
        "target_rainfall",
        "predicted_rainfall",
        "absolute_error"
    ]].head(10).to_string(index=False)
)

print("\n===== ANALYSIS COMPLETED =====")
