
from pathlib import Path
import json
import joblib
import numpy as np
import pandas as pd

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline


# --------------------------------------------------
# Paths and configuration
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = ROOT / "data" / "processed" / "track_6h.csv"
MODEL_DIR = ROOT / "app" / "models" / "artifacts"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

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


# --------------------------------------------------
# Geographic evaluation
# --------------------------------------------------

def haversine_km(lat1, lon1, lat2, lon2):
    """Calculate great-circle distance between coordinate pairs."""

    lat1 = np.radians(np.asarray(lat1, dtype=float))
    lon1 = np.radians(np.asarray(lon1, dtype=float))
    lat2 = np.radians(np.asarray(lat2, dtype=float))
    lon2 = np.radians(np.asarray(lon2, dtype=float))

    dlat = lat2 - lat1
    dlon = (lon2 - lon1 + np.pi) % (2 * np.pi) - np.pi

    a = (
        np.sin(dlat / 2) ** 2
        + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
    )

    a = np.clip(a, 0.0, 1.0)

    return 2 * EARTH_RADIUS_KM * np.arcsin(np.sqrt(a))


def evaluate_predictions(frame, predicted_deltas):
    """Evaluate predicted six-hour positions against observed positions."""

    predicted_lat = frame["LAT"].to_numpy() + predicted_deltas[:, 0]
    predicted_lon = frame["LON"].to_numpy() + predicted_deltas[:, 1]

    # Normalize longitude to [-180, 180).
    predicted_lon = (predicted_lon + 180) % 360 - 180

    errors = haversine_km(
        predicted_lat,
        predicted_lon,
        frame["TARGET_LAT"],
        frame["TARGET_LON"],
    )

    return {
        "samples": int(len(errors)),
        "mean_error_km": round(float(np.mean(errors)), 2),
        "median_error_km": round(float(np.median(errors)), 2),
        "p90_error_km": round(float(np.percentile(errors, 90)), 2),
        "mae_latitude_degrees": round(
            float(mean_absolute_error(
                frame["TARGET_LAT"],
                predicted_lat,
            )),
            4,
        ),
        "mae_longitude_degrees": round(
            float(mean_absolute_error(
                frame["TARGET_LON"],
                predicted_lon,
            )),
            4,
        ),
    }


# --------------------------------------------------
# Load and validate data
# --------------------------------------------------

def main():
    print("Loading processed cyclone dataset...")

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
            f"Missing required columns in {DATA_PATH}: {missing}"
        )

    df["ISO_TIME"] = pd.to_datetime(
        df["ISO_TIME"], errors="coerce", utc=True
    )

    df["TARGET_TIME"] = pd.to_datetime(
        df["TARGET_TIME"], errors="coerce", utc=True
    )

    for column in FEATURES + TARGETS + [
        "LAT", "LON", "TARGET_LAT", "TARGET_LON"
    ]:
        df[column] = pd.to_numeric(df[column], errors="coerce")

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

    # Only train on genuinely six-hour-ahead targets.
    hours_ahead = (
        df["TARGET_TIME"] - df["ISO_TIME"]
    ).dt.total_seconds() / 3600

    df = df[np.isclose(hours_ahead, 6.0)].copy()

    # Exclude impossible geographic coordinates.
    valid_coordinates = (
        df["LAT"].between(-90, 90)
        & df["TARGET_LAT"].between(-90, 90)
        & df["LON"].between(-180, 180)
        & df["TARGET_LON"].between(-180, 180)
    )

    df = df[valid_coordinates].copy()

    # Remove rows without usable model inputs.
    # Imputation below handles remaining feature-level missing values.
    df = df.sort_values("ISO_TIME").reset_index(drop=True)

    print(f"Usable examples: {len(df):,}")
    print(
        "Observation date range:",
        df["ISO_TIME"].min(),
        "to",
        df["ISO_TIME"].max(),
    )

    # --------------------------------------------------
    # Chronological, storm-disjoint split
    # --------------------------------------------------
    #
    # Training: observations before 2020.
    # Validation: observations in 2020-2022.
    # Test: observations in 2023-2025.
    #
    # 2026 and later are kept out of these evaluation
    # periods because the current season is incomplete.
    #
    # Storm IDs are assigned to one split only. If a
    # storm spans multiple periods, it belongs to the
    # period containing its first observed timestamp.

    storm_first = (
        df.groupby("SID")["ISO_TIME"]
        .min()
        .rename("STORM_FIRST_TIME")
    )

    df = df.join(storm_first, on="SID")

    storm_year = df["STORM_FIRST_TIME"].dt.year

    train = df[storm_year < 2020].copy()

    validation = df[
        (storm_year >= 2020) & (storm_year <= 2022)
    ].copy()

    test = df[
        (storm_year >= 2023) & (storm_year <= 2025)
    ].copy()

    if train.empty or validation.empty or test.empty:
        raise ValueError(
            "A chronological split is empty. Check the dataset's "
            "timestamp range and storm IDs before training."
        )

    print("\nDataset split:")
    print(f"Train:      {len(train):,} rows")
    print(f"Validation: {len(validation):,} rows")
    print(f"Test:       {len(test):,} rows")

    print(
        "Unique storms — train/validation/test:",
        train["SID"].nunique(),
        validation["SID"].nunique(),
        test["SID"].nunique(),
    )

    # Verify storm IDs cannot appear in multiple splits.
    train_ids = set(train["SID"])
    validation_ids = set(validation["SID"])
    test_ids = set(test["SID"])

    assert train_ids.isdisjoint(validation_ids)
    assert train_ids.isdisjoint(test_ids)
    assert validation_ids.isdisjoint(test_ids)

    # --------------------------------------------------
    # Baselines
    # --------------------------------------------------

    print("\nEvaluating stationary baseline...")

    stationary = np.zeros((len(test), 2), dtype=float)

    stationary_metrics = evaluate_predictions(
        test, stationary
    )

    print(json.dumps(stationary_metrics, indent=2))

    print("\nEvaluating motion-persistence baseline...")

    # The preceding displacement is based on the previous
    # observation. Doubling it approximates six-hour motion
    # if that previous observation was three hours earlier.
    # This is a baseline, not a guaranteed six-hour forecast.

    previous_delta = test[
        ["PREV_DELTA_LAT", "PREV_DELTA_LON"]
    ].to_numpy(dtype=float)

    previous_delta = np.nan_to_num(
        previous_delta, nan=0.0, posinf=0.0, neginf=0.0
    )

    motion_prediction = previous_delta * 2.0

    motion_metrics = evaluate_predictions(
        test, motion_prediction
    )

    print(json.dumps(motion_metrics, indent=2))

    # --------------------------------------------------
    # Train the model
    # --------------------------------------------------

    print("\nTraining Random Forest model...")

    model = Pipeline(
        steps=[
            (
                "imputer",
                SimpleImputer(strategy="median"),
            ),
            (
                "regressor",
                RandomForestRegressor(
                    n_estimators=250,
                    max_depth=20,
                    min_samples_leaf=3,
                    max_features=0.9,
                    n_jobs=-1,
                    random_state=42,
                ),
            ),
        ]
    )

    X_train = train[FEATURES]
    y_train = train[TARGETS]

    X_validation = validation[FEATURES]
    y_validation = validation[TARGETS]

    model.fit(X_train, y_train)

    validation_predictions = model.predict(X_validation)

    validation_metrics = evaluate_predictions(
        validation, validation_predictions
    )

    print("\nValidation results:")
    print(json.dumps(validation_metrics, indent=2))

    # --------------------------------------------------
    # Final test evaluation
    # --------------------------------------------------

    test_predictions = model.predict(test[FEATURES])

    test_metrics = evaluate_predictions(
        test, test_predictions
    )

    print("\nFinal test results:")
    print(json.dumps(test_metrics, indent=2))

    # --------------------------------------------------
    # Save model and evaluation report
    # --------------------------------------------------

    model_path = MODEL_DIR / "track_6h_rf.joblib"

    joblib.dump(
        {
            "model": model,
            "features": FEATURES,
            "targets": TARGETS,
            "forecast_horizon_hours": 6,
            "model_type": "RandomForestRegressor",
        },
        model_path,
    )

    report = {
        "model": "RandomForestRegressor",
        "forecast_horizon_hours": 6,
        "feature_columns": FEATURES,
        "target_columns": TARGETS,
        "split": {
            "train_rows": int(len(train)),
            "validation_rows": int(len(validation)),
            "test_rows": int(len(test)),
            "train_storms": int(train["SID"].nunique()),
            "validation_storms": int(validation["SID"].nunique()),
            "test_storms": int(test["SID"].nunique()),
        },
        "baselines": {
            "stationary": stationary_metrics,
            "motion_persistence": motion_metrics,
        },
        "validation": validation_metrics,
        "test": test_metrics,
        "notes": [
            "Splits are chronological and storm-disjoint.",
            "2026 and later observations are excluded from evaluation.",
            "Results are historical offline evaluation, not operational forecast skill.",
            "The motion-persistence baseline assumes the previous displacement "
            "represents approximately three hours of movement.",
        ],
    }

    report_path = MODEL_DIR / "track_6h_metrics.json"

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=2)

    print("\nSaved model:")
    print(model_path)

    print("\nSaved evaluation report:")
    print(report_path)

    print("\nTraining complete.")


if __name__ == "__main__":
    main()
