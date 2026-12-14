
import pandas as pd
import numpy as np

from pathlib import Path

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer

from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression

from sklearn.metrics import mean_absolute_error
from sklearn.metrics import mean_squared_error, r2_score


# File paths
BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "dataset" / "rainfall_ml_training_data.csv"

# Load dataset
df = pd.read_csv(DATA_FILE)
df["target_date"] = pd.to_datetime(df["target_date"])

# Chronological split (same method as previous step)
unique_dates = sorted(df["target_date"].unique())
cutoff_index = int(len(unique_dates) * 0.8)
cutoff_date = unique_dates[cutoff_index]

train_df = df[df["target_date"] < cutoff_date].copy()
test_df = df[df["target_date"] >= cutoff_date].copy()

# Features and target
features = [
    "station",
    "latitude",
    "longitude",
    "day1_rainfall",
    "day2_rainfall",
    "day3_rainfall",
    "month",
]

target = "target_rainfall"

X_train = train_df[features]
X_test = test_df[features]

y_train = train_df[target]
y_test = test_df[target]

# Preprocessing
numeric_features = [
    "latitude",
    "longitude",
    "day1_rainfall",
    "day2_rainfall",
    "day3_rainfall",
    "month",
]

categorical_features = ["station"]

numeric_transformer = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler()),
])

categorical_transformer = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("onehot", OneHotEncoder(handle_unknown="ignore")),
])

preprocessor = ColumnTransformer(transformers=[
    ("num", numeric_transformer, numeric_features),
    ("cat", categorical_transformer, categorical_features),
])

# Models
models = {
    "Linear Regression": LinearRegression(),

    "Random Forest": RandomForestRegressor(
        n_estimators=300,
        max_depth=10,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1,
    ),
}

print("\n===== RAINFALL MODEL TRAINING =====")
print("Training records:", len(X_train))
print("Testing records:", len(X_test))
print("Cutoff date:", cutoff_date.date())

results = []

# Train and evaluate models
for name, model in models.items():

    pipeline = Pipeline(steps=[
        ("preprocessor", preprocessor),
        ("model", model),
    ])

    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(X_test)

    # Rainfall cannot be negative
    predictions = np.maximum(predictions, 0)

    mae = mean_absolute_error(y_test, predictions)
    rmse = np.sqrt(mean_squared_error(y_test, predictions))
    r2 = r2_score(y_test, predictions)

    results.append({
        "Model": name,
        "MAE": mae,
        "RMSE": rmse,
        "R2 Score": r2,
    })

# Persistence baseline: predict using Day 3 rainfall
baseline_predictions = np.maximum(
    X_test["day3_rainfall"].to_numpy(),
    0
)

results.append({
    "Model": "Day 3 Baseline",
    "MAE": mean_absolute_error(y_test, baseline_predictions),
    "RMSE": np.sqrt(
        mean_squared_error(y_test, baseline_predictions)
    ),
    "R2 Score": r2_score(y_test, baseline_predictions),
})

# Display comparison
results_df = pd.DataFrame(results)

print("\n===== MODEL PERFORMANCE COMPARISON =====")
print(results_df.to_string(index=False, float_format="%.3f"))

print("\n===== TRAINING COMPLETED =====")
