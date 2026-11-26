from pathlib import Path
from datetime import datetime, timezone

import joblib
import numpy as np
import pandas as pd

from app.config import PROJECT_ROOT, get_env
from app.models.geo import destination, bearing_deg, haversine_km


# ============================================================
# MODEL CONFIGURATION
# ============================================================

MODEL_DIR = Path(
    get_env(
        "MODEL_DIR",
        str(PROJECT_ROOT / "app" / "models" / "artifacts"),
    )
)

TRACK_MODEL_PATH = MODEL_DIR / "track_6h_xgb.joblib"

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


# ============================================================
# MODEL LOADING
# ============================================================

def load_track_model(model_path: Path):
    """
    Load a serialized track model.

    Supports dictionary artifacts containing model metadata
    and directly serialized model objects.
    """

    if not model_path.exists():
        print(f"[WARNING] Track model not found: {model_path}")
        return None

    try:
        artifact = joblib.load(model_path)

        if isinstance(artifact, dict):
            model = artifact.get("model")

            if model is None:
                raise ValueError(
                    "Model artifact does not contain a 'model' entry."
                )

            return {
                "model": model,
                "features": artifact.get("features", FEATURES),
                "targets": artifact.get("targets", []),
                "model_type": artifact.get(
                    "model_type",
                    model_path.stem,
                ),
                "forecast_horizon_hours": artifact.get(
                    "forecast_horizon_hours",
                    6,
                ),
            }

        return {
            "model": artifact,
            "features": FEATURES,
            "targets": [],
            "model_type": model_path.stem,
            "forecast_horizon_hours": 6,
        }

    except Exception as exc:
        print(
            f"[ERROR] Could not load {model_path.name}: {exc}"
        )
        return None


TRACK_ARTIFACT = load_track_model(TRACK_MODEL_PATH)

# ============================================================
# FEATURE ENGINEERING
# ============================================================

def build_features(
    lat,
    lon,
    prev_lat,
    prev_lon,
    wind_kt,
    timestamp,
):
    """
    Build features in the same order used during training.

    Feature order:
        LAT, LON,
        PREV_DELTA_LAT, PREV_DELTA_LON,
        WIND_KT,
        MONTH_SIN, MONTH_COS,
        HOUR_SIN, HOUR_COS
    """

    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)

    timestamp = timestamp.astimezone(timezone.utc)

    month_angle = 2 * np.pi * (timestamp.month - 1) / 12
    hour_angle = 2 * np.pi * timestamp.hour / 24

    delta_lat = lat - prev_lat

    # Handle longitude changes across the international date line.
    delta_lon = (lon - prev_lon + 180) % 360 - 180

    values = [
        float(lat),
        float(lon),
        float(delta_lat),
        float(delta_lon),
        float(wind_kt),
        float(np.sin(month_angle)),
        float(np.cos(month_angle)),
        float(np.sin(hour_angle)),
        float(np.cos(hour_angle)),
    ]

    return pd.DataFrame([values], columns=FEATURES)


# ============================================================
# SEVERITY CLASSIFICATION
# ============================================================

def severity_label(wind_kt):
    """Return an approximate tropical cyclone severity label."""

    wind_kt = float(wind_kt)

    if wind_kt < 34:
        return "Depression / below tropical-storm threshold"
    elif wind_kt < 64:
        return "Tropical storm"
    elif wind_kt < 83:
        return "Category 1 equivalent"
    elif wind_kt < 96:
        return "Category 2 equivalent"
    elif wind_kt < 113:
        return "Category 3 equivalent"
    elif wind_kt < 137:
        return "Category 4 equivalent"

    return "Category 5 equivalent"


# ============================================================
# TRACK FORECASTING
# ============================================================

def forecast_track(
    lat,
    lon,
    wind_kt=45,
    pressure_mb=990,
    prev_lat=None,
    prev_lon=None,
    steps=8,
    interval_hours=6,
):
    """
    Forecast a cyclone track.

    Uses the trained model for its six-hour forecast horizon.
    Other intervals use a motion-persistence baseline.

    Wind and pressure values are held constant because this
    function does not contain trained intensity-prediction models.

    This is a research prototype, not an operational forecast.
    """

    # --------------------------------------------------------
    # Validate and normalize inputs
    # --------------------------------------------------------

    lat = float(lat)
    lon = float(lon)
    wind_kt = float(wind_kt)
    pressure_mb = float(pressure_mb)

    if not -90 <= lat <= 90:
        raise ValueError("Latitude must be between -90 and 90.")

    if not -180 <= lon <= 180:
        raise ValueError("Longitude must be between -180 and 180.")

    if wind_kt < 0:
        raise ValueError("Wind speed cannot be negative.")

    steps = max(1, min(int(steps), 20))
    interval_hours = max(1, min(int(interval_hours), 24))

    lon = (lon + 180) % 360 - 180

    # Use previous position only when both coordinates are provided.
    has_previous_position = (
        prev_lat is not None and prev_lon is not None
    )

    if has_previous_position:
        prev_lat = float(prev_lat)
        prev_lon = float(prev_lon)

        if not -90 <= prev_lat <= 90:
            raise ValueError(
                "Previous latitude must be between -90 and 90."
            )

        prev_lon = (prev_lon + 180) % 360 - 180

    else:
        prev_lat = lat
        prev_lon = lon

    forecast_time = datetime.now(timezone.utc)

    # --------------------------------------------------------
    # Initialize forecast
    # --------------------------------------------------------

    output = [
        {
            "step": 0,
            "hours_ahead": 0,
            "lat": lat,
            "lon": lon,
            "wind_kt": wind_kt,
            "pressure_mb": pressure_mb,
            "severity": severity_label(wind_kt),
            "source": "current position",
        }
    ]

    cur_lat = lat
    cur_lon = lon

    old_lat = prev_lat
    old_lon = prev_lon

    cur_wind = wind_kt
    cur_pressure = pressure_mb

    # --------------------------------------------------------
    # Select the model
    # --------------------------------------------------------

    track_artifact = TRACK_ARTIFACT

    ml_model = (
        track_artifact["model"]
        if track_artifact is not None
        else None
    )

    model_name = (
        track_artifact["model_type"]
        if track_artifact is not None
        else "unavailable"
    )

    model_horizon = (
        track_artifact["forecast_horizon_hours"]
        if track_artifact is not None
        else 6
    )

    use_ml = (
        ml_model is not None
        and interval_hours == model_horizon
        and model_horizon == 6
    )

    if use_ml:
        print(f"[INFO] Using track model: {model_name}")
    else:
        print(
            "[INFO] Using motion-persistence baseline "
            "for this forecast."
        )

    # --------------------------------------------------------
    # Generate forecast points
    # --------------------------------------------------------

    for i in range(1, steps + 1):

        next_lat = None
        next_lon = None
        source = None

        # ----------------------------------------------------
        # Attempt ML prediction
        # ----------------------------------------------------

        if use_ml:
            features = build_features(
                lat=cur_lat,
                lon=cur_lon,
                prev_lat=old_lat,
                prev_lon=old_lon,
                wind_kt=cur_wind,
                timestamp=forecast_time,
            )

            try:
                predicted_delta = np.asarray(
                    ml_model.predict(features)
                )

                # Expected prediction shape: (1, 2)
                if (
                    predicted_delta.ndim != 2
                    or predicted_delta.shape[0] < 1
                    or predicted_delta.shape[1] < 2
                ):
                    raise ValueError(
                        "The track model must predict "
                        "latitude and longitude displacement."
                    )

                delta_lat = float(predicted_delta[0, 0])
                delta_lon = float(predicted_delta[0, 1])

                if not (
                    np.isfinite(delta_lat)
                    and np.isfinite(delta_lon)
                ):
                    raise ValueError(
                        "The model returned non-finite coordinates."
                    )

                next_lat = cur_lat + delta_lat
                next_lon = cur_lon + delta_lon

                source = f"{model_name} six-hour model"

            except Exception as exc:
                print(
                    f"[WARNING] Track model prediction failed: {exc}"
                )

        # ----------------------------------------------------
        # Motion-persistence fallback
        # ----------------------------------------------------

        if next_lat is None or next_lon is None:

            if has_previous_position or i > 1:
                delta_lat = cur_lat - old_lat
                delta_lon = (cur_lon - old_lon + 180) % 360 - 180

                # Scale observed displacement when the requested
                # forecast interval differs from six hours.
                scale = interval_hours / 6.0

                next_lat = cur_lat + delta_lat * scale
                next_lon = cur_lon + delta_lon * scale

                source = "motion-persistence baseline"

            else:
                # No movement information is available.
                next_lat = cur_lat
                next_lon = cur_lon

                source = "stationary baseline; no prior position"

        # ----------------------------------------------------
        # Keep coordinates within valid geographic bounds
        # ----------------------------------------------------

        next_lat = float(np.clip(next_lat, -90.0, 90.0))
        next_lon = float((next_lon + 180) % 360 - 180)

        # ----------------------------------------------------
        # Record forecast point
        # ----------------------------------------------------

        forecast_point = {
            "step": i,
            "hours_ahead": i * interval_hours,
            "lat": next_lat,
            "lon": next_lon,
            "wind_kt": cur_wind,
            "pressure_mb": cur_pressure,
            "severity": severity_label(cur_wind),
            "source": source,
        }

        output.append(forecast_point)

        # Update recursive state for the next step.
        old_lat = cur_lat
        old_lon = cur_lon

        cur_lat = next_lat
        cur_lon = next_lon

    # IMPORTANT: Return the completed list.
    return output