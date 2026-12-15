
import joblib
import numpy as np
import pandas as pd

from pathlib import Path

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression


BASE_DIR = Path(__file__).resolve().parent

DATA_FILE = BASE_DIR / "dataset" / "rainfall_ml_training_data.csv"

MODEL_DIR = BASE_DIR / "rainfall" / "ml_models"

MODEL_FILE = MODEL_DIR / "experimental_rainfall_model.joblib"


def main():

    df = pd.read_csv(DATA_FILE)

    required_columns = [
        "station",
        "latitude",
        "longitude",
        "day1_rainfall",
        "day2_rainfall",
        "day3_rainfall",
        "month",
        "target_rainfall",
    ]

    df = df[required_columns].dropna()

    df["month_sin"] = np.sin(
        2 * np.pi * df["month"] / 12
    )

    df["month_cos"] = np.cos(
        2 * np.pi * df["month"] / 12
    )

    df["recent_mean"] = df[
        ["day1_rainfall", "day2_rainfall", "day3_rainfall"]
    ].mean(axis=1)

    df["recent_max"] = df[
        ["day1_rainfall", "day2_rainfall", "day3_rainfall"]
    ].max(axis=1)

    df["rainfall_change"] = (
        df["day3_rainfall"] - df["day1_rainfall"]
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
                ("scaler", StandardScaler()),
            ]),
            numeric_features,
        ),
        (
            "cat",
            OneHotEncoder(handle_unknown="ignore"),
            categorical_features,
        ),
    ])

    pipeline = Pipeline([
        ("preprocessor", preprocessor),
        ("model", LinearRegression()),
    ])

    pipeline.fit(
        df[features],
        df["target_rainfall"],
    )

    station_coordinates = (
        df.groupby("station")[["latitude", "longitude"]]
        .median()
        .to_dict("index")
    )

    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    model_bundle = {
        "pipeline": pipeline,
        "features": features,
        "station_coordinates": station_coordinates,
        "training_records": len(df),
        "model_name": "Experimental Linear Regression",
        "dataset": "Historical NWIC rainfall data",
        "warning": (
            "Research demonstration only. "
            "Not validated for operational forecasting "
            "or emergency warnings."
        ),
    }

    joblib.dump(model_bundle, MODEL_FILE)

    print("\n===== EXPERIMENTAL MODEL SAVED =====")
    print("Training records:", len(df))
    print("Stations:", len(station_coordinates))
    print("Model file:", MODEL_FILE)
    print("Status: Experimental research demonstration only")
    print("====================================")


if __name__ == "__main__":
    main()
