from pathlib import Path
import joblib
import numpy as np
import pandas as pd

from app.models.predictor import build_features
from app.models.geo import haversine_km

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "processed" / "track_6h_calendar_year_v2.csv"
XGB_MODEL_PATH = ROOT / "app" / "models" / "artifacts" / "track_6h_xgb.joblib"
RF_MODEL_PATH = ROOT / "app" / "models" / "artifacts" / "track_6h_random_forest.joblib"

TEST_YEARS = {2023, 2024, 2025}
HORIZONS = [6, 12, 24, 48]
STEP_HOURS = 6
MAX_STORMS = None  # Set to e.g. 10 for a quick smoke test.

FEATURES = [
    "LAT", "LON", "PREV_DELTA_LAT", "PREV_DELTA_LON", "WIND_KT",
    "MONTH_SIN", "MONTH_COS", "HOUR_SIN", "HOUR_COS",
]


def distance_km(lat1, lon1, lat2, lon2):
    return float(haversine_km(lat1, lon1, lat2, lon2))


def load_model(path, default_name):
    if not path.exists():
        raise FileNotFoundError(f"{default_name} model not found: {path}")
    artifact = joblib.load(path)
    if isinstance(artifact, dict) and "model" in artifact:
        model = artifact["model"]
        model_features = artifact.get("features", FEATURES)
        name = artifact.get("model_type", default_name)
    else:
        model, model_features, name = artifact, FEATURES, default_name
    if list(model_features) != FEATURES:
        raise ValueError(
            f"{default_name} feature order mismatch. Found {model_features}; "
            f"expected {FEATURES}"
        )
    return model, name


def predict_delta(model, lat, lon, prev_lat, prev_lon, wind, timestamp):
    features = build_features(
        lat=lat, lon=lon, prev_lat=prev_lat, prev_lon=prev_lon,
        wind_kt=wind, timestamp=timestamp.to_pydatetime(),
    )
    prediction = np.asarray(model.predict(features))
    if prediction.ndim != 2 or prediction.shape[0] < 1 or prediction.shape[1] < 2:
        raise ValueError(f"Unexpected model prediction shape: {prediction.shape}")
    return float(prediction[0, 0]), float(prediction[0, 1])


def main():
    print("=" * 76)
    print("STORMPATH AI — PERSISTENCE vs XGBOOST vs RANDOM FOREST")
    print("=" * 76)

    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

    xgb_model, xgb_name = load_model(XGB_MODEL_PATH, "XGBoost")
    rf_model, rf_name = load_model(RF_MODEL_PATH, "Random Forest")
    df = pd.read_csv(DATA_PATH)

    required = {
        "SID", "SEASON", "ISO_TIME", "TARGET_TIME", "LAT", "LON",
        "PREV_LAT", "PREV_LON", "TARGET_LAT", "TARGET_LON", "WIND_KT",
        *FEATURES,
    }
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    df["ISO_TIME"] = pd.to_datetime(df["ISO_TIME"], utc=True, errors="coerce")
    df["TARGET_TIME"] = pd.to_datetime(df["TARGET_TIME"], utc=True, errors="coerce")
    df["SEASON"] = pd.to_numeric(df["SEASON"], errors="coerce")
    numeric_cols = [
        "LAT", "LON", "PREV_LAT", "PREV_LON", "TARGET_LAT", "TARGET_LON",
        "WIND_KT", "MONTH_SIN", "MONTH_COS", "HOUR_SIN", "HOUR_COS",
    ]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=[
        "SID", "SEASON", "ISO_TIME", "TARGET_TIME", "LAT", "LON",
        "PREV_LAT", "PREV_LON", "TARGET_LAT", "TARGET_LON", "WIND_KT",
        "MONTH_SIN", "MONTH_COS", "HOUR_SIN", "HOUR_COS",
    ]).copy()
    df = df[(df["TARGET_TIME"] - df["ISO_TIME"]) == pd.Timedelta(hours=STEP_HOURS)].copy()

    # Keep whole storms whose first observation is in the held-out years.
    first_year = df.groupby("SID")["ISO_TIME"].min().dt.year
    test_ids = first_year[first_year.isin(TEST_YEARS)].index
    test = df[df["SID"].isin(test_ids)].sort_values(["SID", "ISO_TIME"]).copy()
    test = test.drop_duplicates(subset=["SID", "ISO_TIME"], keep="last")

    print(f"Dataset rows after cleaning: {len(df):,}")
    print(f"Test rows: {len(test):,}")
    print(f"Test first-observation years: {sorted(TEST_YEARS)}")
    print(f"Test storms available: {test['SID'].nunique():,}")
    print(f"Models: {xgb_name}, {rf_name}, and persistence")
    print(f"Horizons: {HORIZONS} hours")
    if test.empty:
        raise ValueError("No six-hour test observations found.")

    storm_groups = {
        sid: group.sort_values("ISO_TIME").reset_index(drop=True)
        for sid, group in test.groupby("SID", sort=True)
    }
    storm_ids = sorted(storm_groups)
    if MAX_STORMS is not None:
        storm_ids = storm_ids[:MAX_STORMS]

    records = []
    required_steps = max(HORIZONS) // STEP_HOURS

    for storm_number, sid in enumerate(storm_ids, start=1):
        storm = storm_groups[sid]
        actual_by_time = {row.ISO_TIME: row for row in storm.itertuples(index=False)}

        for start_idx in range(len(storm)):
            start = storm.iloc[start_idx]
            start_time = start["ISO_TIME"]
            required_times = [
                start_time + pd.Timedelta(hours=STEP_HOURS * step)
                for step in range(1, required_steps + 1)
            ]
            # All approaches use identical starting samples with complete 48h tracks.
            if not all(t in actual_by_time for t in required_times):
                continue

            current_lat = float(start["LAT"])
            current_lon = float(start["LON"])
            previous_lat = float(start["PREV_LAT"])
            previous_lon = float(start["PREV_LON"])
            wind = float(start["WIND_KT"])

            states = {
                "xgb": {
                    "model": xgb_model, "lat": current_lat, "lon": current_lon,
                    "prev_lat": previous_lat, "prev_lon": previous_lon,
                },
                "random_forest": {
                    "model": rf_model, "lat": current_lat, "lon": current_lon,
                    "prev_lat": previous_lat, "prev_lon": previous_lon,
                },
            }
            base_dlat = current_lat - previous_lat
            base_dlon = (current_lon - previous_lon + 180) % 360 - 180

            for step in range(1, required_steps + 1):
                forecast_time = start_time + pd.Timedelta(hours=STEP_HOURS * (step - 1))
                target_time = start_time + pd.Timedelta(hours=STEP_HOURS * step)
                actual = actual_by_time[target_time]
                actual_lat, actual_lon = float(actual.LAT), float(actual.LON)
                predictions = {}

                for key, state in states.items():
                    dlat, dlon = predict_delta(
                        state["model"], state["lat"], state["lon"],
                        state["prev_lat"], state["prev_lon"], wind, forecast_time,
                    )
                    next_lat = float(np.clip(state["lat"] + dlat, -90, 90))
                    next_lon = float((state["lon"] + dlon + 180) % 360 - 180)
                    predictions[key] = (next_lat, next_lon)
                    state["prev_lat"], state["prev_lon"] = state["lat"], state["lon"]
                    state["lat"], state["lon"] = next_lat, next_lon

                base_lat = float(np.clip(current_lat + step * base_dlat, -90, 90))
                base_lon = float((current_lon + step * base_dlon + 180) % 360 - 180)
                hours = STEP_HOURS * step
                if hours not in HORIZONS:
                    continue

                row = {
                    "SID": sid, "SEASON": int(start["SEASON"]),
                    "start_time": start_time, "target_time": target_time,
                    "hours_ahead": hours, "actual_lat": actual_lat, "actual_lon": actual_lon,
                    "baseline_lat": base_lat, "baseline_lon": base_lon,
                    "baseline_error_km": distance_km(actual_lat, actual_lon, base_lat, base_lon),
                }
                for key, (pred_lat, pred_lon) in predictions.items():
                    row[f"{key}_lat"] = pred_lat
                    row[f"{key}_lon"] = pred_lon
                    row[f"{key}_error_km"] = distance_km(
                        actual_lat, actual_lon, pred_lat, pred_lon
                    )
                records.append(row)

        if storm_number % 100 == 0 or storm_number == len(storm_ids):
            print(f"Processed {storm_number:,}/{len(storm_ids):,} storms")

    results = pd.DataFrame(records)
    if results.empty:
        raise ValueError(
            "No validation samples generated. Check for continuous six-hour "
            "observations through the maximum horizon."
        )

    summary = results.groupby("hours_ahead").agg(
        samples=("SID", "size"),
        storms=("SID", "nunique"),
        baseline_mean_km=("baseline_error_km", "mean"),
        baseline_median_km=("baseline_error_km", "median"),
        baseline_p90_km=("baseline_error_km", lambda s: s.quantile(0.90)),
        xgb_mean_km=("xgb_error_km", "mean"),
        xgb_median_km=("xgb_error_km", "median"),
        xgb_p90_km=("xgb_error_km", lambda s: s.quantile(0.90)),
        random_forest_mean_km=("random_forest_error_km", "mean"),
        random_forest_median_km=("random_forest_error_km", "median"),
        random_forest_p90_km=("random_forest_error_km", lambda s: s.quantile(0.90)),
    ).reset_index()

    for key in ("xgb", "random_forest"):
        summary[f"{key}_improvement_vs_baseline_pct"] = (
            (summary["baseline_mean_km"] - summary[f"{key}_mean_km"])
            / summary["baseline_mean_km"].replace(0, np.nan) * 100
        )

    if summary["samples"].nunique() != 1:
        raise RuntimeError("Sample counts differ across horizons; review evaluation logic.")

    output_dir = ROOT / "results" / "validation"
    output_dir.mkdir(parents=True, exist_ok=True)
    samples_path = output_dir / "track_validation_comparison_samples.csv"
    summary_path = output_dir / "track_validation_comparison_summary.csv"
    results.to_csv(samples_path, index=False)
    summary.to_csv(summary_path, index=False)

    print("\n" + "=" * 76)
    print("VALIDATION RESULTS — POSITION ERROR IN KM (LOWER IS BETTER)")
    print("=" * 76)
    print(summary.round(2).to_string(index=False))
    print(f"\nDetailed results: {samples_path}")
    print(f"Summary results:  {summary_path}")
    print(
        "\nForecasts are recursively rolled forward from identical starting "
        "observations. Verify both models excluded these test storms during training "
        "before reporting these as strictly held-out results."
    )


if __name__ == "__main__":
    main()
