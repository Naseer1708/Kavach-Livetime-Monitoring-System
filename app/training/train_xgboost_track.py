from pathlib import Path
import json

import joblib
import numpy as np
import pandas as pd

from sklearn.impute import SimpleImputer
from sklearn.multioutput import MultiOutputRegressor
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error
from xgboost import XGBRegressor


# ============================================================
# CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = ROOT / "data" / "processed" / "track_6h_calendar_year_v2.csv"
MODEL_DIR = ROOT / "app" / "models" / "artifacts"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

MODEL_PATH = MODEL_DIR / "track_6h_xgb.joblib"
REPORT_PATH = MODEL_DIR / "track_6h_xgb_metrics.json"

FEATURES = [
    "LAT",
    "LON",
    "PREV_DELTA_LAT",
    "PREV_DELTA_LON",
    "WIND_KT",
    "MONTH_SIN",
    "MONTH_COS",
    "HOUR_SIN",
    "HOUR_COS",
]

TARGETS = ["DELTA_LAT", "DELTA_LON"]

EARTH_RADIUS_KM = 6371.0


# ============================================================
# EVALUATION METRICS
# ============================================================

def haversine_km(lat1, lon1, lat2, lon2):
    """Calculate great-circle distance in kilometres."""

    lat1 = np.radians(np.asarray(lat1, dtype=float))
    lon1 = np.radians(np.asarray(lon1, dtype=float))
    lat2 = np.radians(np.asarray(lat2, dtype=float))
    lon2 = np.radians(np.asarray(lon2, dtype=float))

    dlat = lat2 - lat1
    dlon = (lon2 - lon1 + np.pi) % (2 * np.pi) - np.pi

    a = (
        np.sin(dlat / 2) ** 2
        + np.cos(lat1)
        * np.cos(lat2)
        * np.sin(dlon / 2) ** 2
    )

    a = np.clip(a, 0.0, 1.0)

    return (
        2
        * EARTH_RADIUS_KM
        * np.arcsin(np.sqrt(a))
    )


def evaluate_predictions(frame, predicted_deltas):
    """Evaluate predicted six-hour cyclone positions."""

    predicted_lat = (
        frame["LAT"].to_numpy()
        + predicted_deltas[:, 0]
    )

    predicted_lon = (
        frame["LON"].to_numpy()
        + predicted_deltas[:, 1]
    )

    # Normalize longitude around the international date line.
    predicted_lon = (
        (predicted_lon + 180) % 360
    ) - 180

    errors = haversine_km(
        predicted_lat,
        predicted_lon,
        frame["TARGET_LAT"],
        frame["TARGET_LON"],
    )

    return {
        "samples": int(len(errors)),
        "mean_error_km": round(float(errors.mean()), 2),
        "median_error_km": round(
            float(np.median(errors)), 2
        ),
        "p90_error_km": round(
            float(np.percentile(errors, 90)), 2
        ),
        "mae_latitude_degrees": round(
            float(
                mean_absolute_error(
                    frame["TARGET_LAT"],
                    predicted_lat,
                )
            ),
            4,
        ),
        "mae_longitude_degrees": round(
            float(
                mean_absolute_error(
                    frame["TARGET_LON"],
                    predicted_lon,
                )
            ),
            4,
        ),
    }


# ============================================================
# DATA PREPARATION
# ============================================================

def load_dataset():
    print("Loading cyclone dataset...")

    df = pd.read_csv(DATA_PATH)

    required = FEATURES + TARGETS + [
        "SID",
        "ISO_TIME",
        "TARGET_TIME",
        "TARGET_LAT",
        "TARGET_LON",
    ]

    missing = sorted(set(required) - set(df.columns))

    if missing:
        raise ValueError(
            f"Dataset is missing columns: {missing}"
        )

    df["ISO_TIME"] = pd.to_datetime(
        df["ISO_TIME"],
        errors="coerce",
        utc=True,
    )

    df["TARGET_TIME"] = pd.to_datetime(
        df["TARGET_TIME"],
        errors="coerce",
        utc=True,
    )

    numeric_columns = FEATURES + TARGETS + [
        "LAT",
        "LON",
        "TARGET_LAT",
        "TARGET_LON",
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce",
        )

    df = df.dropna(
        subset=[
            "SID",
            "ISO_TIME",
            "TARGET_TIME",
            "LAT",
            "LON",
            "TARGET_LAT",
            "TARGET_LON",
            *TARGETS,
        ]
    ).copy()

    # Require exactly six hours between observation and target.
    lead_hours = (
        df["TARGET_TIME"] - df["ISO_TIME"]
    ).dt.total_seconds() / 3600

    df = df[np.isclose(lead_hours, 6.0)].copy()

    valid_coordinates = (
        df["LAT"].between(-90, 90)
        & df["TARGET_LAT"].between(-90, 90)
        & df["LON"].between(-180, 180)
        & df["TARGET_LON"].between(-180, 180)
    )

    df = df[valid_coordinates].copy()

    df = df.sort_values(
        "ISO_TIME"
    ).reset_index(drop=True)

    print(f"Usable examples: {len(df):,}")

    return df


def create_splits(df):
    """
    Match the Random Forest chronological, storm-disjoint split.

    Train: storms first observed before 2020.
    Validation: storms first observed during 2020-2022.
    Test: storms first observed during 2023-2025.
    """

    storm_first = df.groupby("SID")["ISO_TIME"].min()

    df = df.join(
        storm_first.rename("STORM_FIRST_TIME"),
        on="SID",
    )

    storm_year = df["STORM_FIRST_TIME"].dt.year

    train = df[storm_year < 2020].copy()

    validation = df[
        (storm_year >= 2020)
        & (storm_year <= 2022)
    ].copy()

    test = df[
        (storm_year >= 2023)
        & (storm_year <= 2025)
    ].copy()

    if train.empty or validation.empty or test.empty:
        raise ValueError(
            "One or more dataset splits are empty."
        )

    # Ensure a storm cannot appear in multiple splits.
    train_ids = set(train["SID"])
    validation_ids = set(validation["SID"])
    test_ids = set(test["SID"])

    assert train_ids.isdisjoint(validation_ids)
    assert train_ids.isdisjoint(test_ids)
    assert validation_ids.isdisjoint(test_ids)

    print("\nDataset split:")
    print(f"Train:      {len(train):,}")
    print(f"Validation: {len(validation):,}")
    print(f"Test:       {len(test):,}")

    print("\nUnique storms:")
    print(f"Train:      {train['SID'].nunique():,}")
    print(
        f"Validation: {validation['SID'].nunique():,}"
    )
    print(f"Test:       {test['SID'].nunique():,}")

    return train, validation, test


# ============================================================
# BASELINES
# ============================================================

def evaluate_baselines(test):
    print("\nEvaluating stationary baseline...")

    stationary = np.zeros(
        (len(test), 2),
        dtype=float,
    )

    stationary_metrics = evaluate_predictions(
        test,
        stationary,
    )

    print(json.dumps(stationary_metrics, indent=2))

    print("\nEvaluating motion-persistence baseline...")

    previous_delta = test[
        ["PREV_DELTA_LAT", "PREV_DELTA_LON"]
    ].to_numpy(dtype=float)

    previous_delta = np.nan_to_num(
        previous_delta,
        nan=0.0,
        posinf=0.0,
        neginf=0.0,
    )

    # Approximate a six-hour displacement by doubling
    # the preceding displacement.
    motion_predictions = previous_delta * 2.0

    motion_metrics = evaluate_predictions(
        test,
        motion_predictions,
    )

    print(json.dumps(motion_metrics, indent=2))

    return {
        "stationary": stationary_metrics,
        "motion_persistence": motion_metrics,
    }


# ============================================================
# TRAIN XGBOOST
# ============================================================

def train_model(train):
    print("\nTraining XGBoost...")

    # Train a separate gradient-boosted model for each target.
    # This avoids relying on experimental multi-output support.
    base_model = XGBRegressor(
        objective="reg:squarederror",
        n_estimators=500,
        max_depth=8,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.9,
        min_child_weight=5,
        reg_lambda=5.0,
        tree_method="hist",
        n_jobs=4,
        random_state=42,
        verbosity=0,
    )

    model = Pipeline(
        steps=[
            (
                "imputer",
                SimpleImputer(strategy="median"),
            ),
            (
                "regressor",
                MultiOutputRegressor(base_model),
            ),
        ]
    )

    model.fit(
        train[FEATURES],
        train[TARGETS],
    )

    return model


# ============================================================
# MAIN
# ============================================================

def main():
    df = load_dataset()

    train, validation, test = create_splits(df)

    baselines = evaluate_baselines(test)

    model = train_model(train)

    # Validation evaluation.
    print("\nEvaluating validation set...")

    validation_predictions = model.predict(
        validation[FEATURES]
    )

    validation_metrics = evaluate_predictions(
        validation,
        validation_predictions,
    )

    print(json.dumps(validation_metrics, indent=2))

    # Final test evaluation.
    print("\nEvaluating final test set...")

    test_predictions = model.predict(
        test[FEATURES]
    )

    test_metrics = evaluate_predictions(
        test,
        test_predictions,
    )

    print(json.dumps(test_metrics, indent=2))

    # Save a dictionary compatible with the artifact-loading
    # approach used in app/models/predictor.py.
    artifact = {
        "model": model,
        "features": FEATURES,
        "targets": TARGETS,
        "forecast_horizon_hours": 6,
        "model_type": "XGBoost",
    }

    joblib.dump(artifact, MODEL_PATH)

    # Report feature importance for both output models.
    fitted_regressor = model.named_steps["regressor"]

    feature_importance = {}

    for target_name, estimator in zip(
        TARGETS,
        fitted_regressor.estimators_,
    ):
        importance = estimator.feature_importances_

        feature_importance[target_name] = {
            feature: round(float(value), 6)
            for feature, value in sorted(
                zip(FEATURES, importance),
                key=lambda item: item[1],
                reverse=True,
            )
        }

    report = {
        "model_type": "XGBoost",
        "forecast_horizon_hours": 6,
        "features": FEATURES,
        "targets": TARGETS,
        "split": {
            "train_rows": int(len(train)),
            "validation_rows": int(len(validation)),
            "test_rows": int(len(test)),
            "train_storms": int(train["SID"].nunique()),
            "validation_storms": int(
                validation["SID"].nunique()
            ),
            "test_storms": int(test["SID"].nunique()),
        },
        "baselines": baselines,
        "validation": validation_metrics,
        "test": test_metrics,
        "feature_importance": feature_importance,
    }

    with open(
        REPORT_PATH,
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(report, file, indent=2)

    print("\nModel saved to:")
    print(MODEL_PATH)

    print("\nMetrics saved to:")
    print(REPORT_PATH)

    print("\nTraining complete.")


if __name__ == "__main__":
    main()