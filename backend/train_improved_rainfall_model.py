
import pandas as pd
import numpy as np

from pathlib import Path

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer

from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor

from sklearn.metrics import mean_absolute_error
from sklearn.metrics import mean_squared_error, r2_score


BASE_DIR = Path(__file__).resolve().parent
FILE = BASE_DIR / "dataset" / "rainfall_ml_training_data.csv"

df = pd.read_csv(FILE)
df["target_date"] = pd.to_datetime(df["target_date"])

# Chronological train-test split
unique_dates = sorted(df["target_date"].unique())
cutoff = unique_dates[int(len(unique_dates) * 0.8)]

train = df[df["target_date"] < cutoff].copy()
test = df[df["target_date"] >= cutoff].copy()

# Feature engineering
for data in [train, test]:

    data["month_sin"] = np.sin(
        2 * np.pi * data["month"] / 12
    )

    data["month_cos"] = np.cos(
        2 * np.pi * data["month"] / 12
    )

    data["recent_mean"] = data[
        ["day1_rainfall", "day2_rainfall", "day3_rainfall"]
    ].mean(axis=1)

    data["recent_max"] = data[
        ["day1_rainfall", "day2_rainfall", "day3_rainfall"]
    ].max(axis=1)

    data["rainfall_change"] = (
        data["day3_rainfall"] - data["day1_rainfall"]
    )

features = [
    "station",
    "latitude",
    "longitude",
    "day1_rainfall",
    "day2_rainfall",
    "day3_rainfall",
    "month_sin",
    "month_cos",
    "recent_mean",
    "recent_max",
    "rainfall_change",
]

numeric_features = [
    "latitude",
    "longitude",
    "day1_rainfall",
    "day2_rainfall",
    "day3_rainfall",
    "month_sin",
    "month_cos",
    "recent_mean",
    "recent_max",
    "rainfall_change",
]

categorical_features = ["station"]

preprocessor = ColumnTransformer([
    (
        "num",
        Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler())
        ]),
        numeric_features
    ),
    (
        "cat",
        OneHotEncoder(handle_unknown="ignore"),
        categorical_features
    )
])

models = {
    "Improved Linear Regression": LinearRegression(),

    "Improved Random Forest": RandomForestRegressor(
        n_estimators=300,
        max_depth=10,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )
}

# Overall mean benchmark
mean_value = train["target_rainfall"].mean()

baseline_predictions = np.full(
    len(test),
    mean_value
)

print("\n===== IMPROVED MODEL COMPARISON =====")
print("Training records:", len(train))
print("Testing records:", len(test))
print("Cutoff date:", cutoff.date())

results = []

results.append({
    "Model": "Overall Mean Benchmark",
    "MAE": mean_absolute_error(
        test["target_rainfall"],
        baseline_predictions
    ),
    "RMSE": np.sqrt(mean_squared_error(
        test["target_rainfall"],
        baseline_predictions
    )),
    "R2": r2_score(
        test["target_rainfall"],
        baseline_predictions
    )
})

for name, algorithm in models.items():

    pipeline = Pipeline([
        ("preprocessor", preprocessor),
        ("model", algorithm)
    ])

    pipeline.fit(
        train[features],
        train["target_rainfall"]
    )

    predictions = pipeline.predict(test[features])

    predictions = np.maximum(predictions, 0)

    results.append({
        "Model": name,
        "MAE": mean_absolute_error(
            test["target_rainfall"],
            predictions
        ),
        "RMSE": np.sqrt(mean_squared_error(
            test["target_rainfall"],
            predictions
        )),
        "R2": r2_score(
            test["target_rainfall"],
            predictions
        )
    })

results_df = pd.DataFrame(results)

print("\n===== PERFORMANCE RESULTS =====")
print(
    results_df.to_string(
        index=False,
        float_format="%.3f"
    )
)

print("\n===== TRAINING COMPLETED =====")
