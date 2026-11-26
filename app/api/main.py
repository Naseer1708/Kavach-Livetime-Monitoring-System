
import time
from contextlib import asynccontextmanager

import mlflow
import mlflow.pytorch
import numpy as np
import torch

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field, field_validator

from app.config import PROJECT_ROOT, get_env
from app.models.predictor import forecast_track, severity_label
from app.services import get_weather, location_risk
from app.models.genesis import genesis_screening


# ============================================================
# CONFIGURATION
# ============================================================

MLFLOW_TRACKING_URI = get_env(
    "MLFLOW_TRACKING_URI",
    f"sqlite:///{(PROJECT_ROOT / 'mlflow.db').as_posix()}",
)

MODEL_URI = get_env(
    "MLFLOW_MODEL_URI",
    "models:/StormPath_TCN/1",
)

MODEL_NAME = "StormPath_TCN"
MODEL_VERSION = "1"

EXPECTED_TIMESTEPS = 8
EXPECTED_FEATURES = 10

DEVICE = torch.device("cpu")


# ============================================================
# REGISTERED MODEL STATE
# ============================================================

tcn_model = None
model_load_error = None


# ============================================================
# APPLICATION LIFECYCLE
# ============================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Load the registered TCN model when the API starts.

    The rest of the API remains available if model loading fails.
    In that case, /predict returns HTTP 503.
    """
    global tcn_model, model_load_error

    try:
        mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)

        tcn_model = mlflow.pytorch.load_model(MODEL_URI)
        tcn_model.to(DEVICE)
        tcn_model.eval()

        model_load_error = None

        print(f"Successfully loaded model: {MODEL_URI}")

    except Exception as exc:
        tcn_model = None
        model_load_error = str(exc)

        print(f"WARNING: Could not load registered TCN model: {exc}")

    yield

    tcn_model = None


# ============================================================
# FASTAPI APPLICATION
# ============================================================

app = FastAPI(
    title="StormPath AI API",
    version="0.2.0",
    description=(
        "Research prototype for storm-track forecasting, "
        "weather retrieval, location risk estimation, "
        "genesis screening, and registered TCN inference. "
        "Not for operational warnings."
    ),
    lifespan=lifespan,
)


# ============================================================
# REQUEST MODELS
# ============================================================

class ForecastRequest(BaseModel):
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)

    wind_kt: float = Field(default=45, ge=0, le=250)
    pressure_mb: float = Field(default=990, ge=800, le=1100)

    prev_lat: float | None = Field(default=None, ge=-90, le=90)
    prev_lon: float | None = Field(default=None, ge=-180, le=180)

    steps: int = Field(default=8, ge=1, le=20)
    interval_hours: int = Field(default=6, ge=1, le=24)


class TCNPredictionRequest(BaseModel):
    """
    Input must contain preprocessed features in exactly the same
    order and scale used when training StormPath_TCN.

    Shape: 8 time steps x 10 features.
    """

    sequence: list[list[float]] = Field(
        ...,
        description="Eight time steps, each containing ten features.",
    )

    @field_validator("sequence")
    @classmethod
    def validate_sequence(cls, value):
        if len(value) != EXPECTED_TIMESTEPS:
            raise ValueError(
                f"Expected {EXPECTED_TIMESTEPS} time steps; "
                f"received {len(value)}."
            )

        for index, step in enumerate(value):
            if len(step) != EXPECTED_FEATURES:
                raise ValueError(
                    f"Time step {index} must contain "
                    f"{EXPECTED_FEATURES} features; "
                    f"received {len(step)}."
                )

        array = np.asarray(value, dtype=np.float32)

        if not np.isfinite(array).all():
            raise ValueError(
                "All input feature values must be finite."
            )

        return array.tolist()


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get("/health")
def health():
    """
    Report application and TCN model status.
    """
    return {
        "status": "ok",
        "service": "stormpath-api",
        "version": app.version,
        "tcn_model_loaded": tcn_model is not None,
        "tcn_model_uri": MODEL_URI,
        "tcn_model_error": model_load_error,
    }


# ============================================================
# MODEL INFORMATION
# ============================================================

@app.get("/model-info")
def model_info():
    """
    Report the configured model and inference input/output shapes.
    """
    return {
        "model_name": MODEL_NAME,
        "model_version": MODEL_VERSION,
        "model_uri": MODEL_URI,
        "tracking_uri": MLFLOW_TRACKING_URI,
        "framework": "PyTorch",
        "architecture": "Temporal Convolutional Network",
        "input_timesteps": EXPECTED_TIMESTEPS,
        "input_features_per_timestep": EXPECTED_FEATURES,
        "output_dimensions": 2,
        "device": str(DEVICE),
        "prediction_units": "scaled target values",
        "loaded": tcn_model is not None,
    }


# ============================================================
# REGISTERED TCN PREDICTION
# ============================================================

@app.post("/predict")
def predict_tcn(request: TCNPredictionRequest):
    """
    Run inference using the registered StormPath_TCN model.

    Important:
    - Input must already be preprocessed.
    - Output values are scaled target predictions.
    - They are NOT automatically converted into latitude/longitude.
    """
    if tcn_model is None:
        raise HTTPException(
            status_code=503,
            detail={
                "message": "Registered TCN model is unavailable.",
                "model_uri": MODEL_URI,
                "error": model_load_error,
            },
        )

    start_time = time.perf_counter()

    try:
        sequence = np.asarray(
            request.sequence,
            dtype=np.float32,
        )

        tensor = torch.from_numpy(sequence).unsqueeze(0)

        with torch.inference_mode():
            prediction = tcn_model(tensor)

        prediction_array = (
            prediction.detach().cpu().numpy()
        )

        expected_shape = (1, 2)

        if prediction_array.shape != expected_shape:
            raise ValueError(
                f"Expected output shape {expected_shape}; "
                f"received {prediction_array.shape}."
            )

        if not np.isfinite(prediction_array).all():
            raise ValueError(
                "The model returned non-finite predictions."
            )

        latency_ms = (
            time.perf_counter() - start_time
        ) * 1000.0

        return {
            "model_name": MODEL_NAME,
            "model_version": MODEL_VERSION,
            "prediction": prediction_array[0].tolist(),
            "prediction_units": "scaled target values",
            "input_shape": list(tensor.shape),
            "output_shape": list(prediction_array.shape),
            "latency_ms": round(latency_ms, 3),
            "status": "success",
            "disclaimer": (
                "Research prototype. Output values are scaled "
                "model predictions, not validated geographic "
                "forecasts or official warnings."
            ),
        }

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"TCN prediction failed: {exc}",
        ) from exc


# ============================================================
# WEATHER
# ============================================================

@app.get("/weather")
def weather(
    lat: float = Query(ge=-90, le=90),
    lon: float = Query(ge=-180, le=180),
):
    return get_weather(lat, lon)


# ============================================================
# EXISTING TRACK FORECAST
# ============================================================

@app.post("/forecast")
def forecast(request: ForecastRequest):
    points = forecast_track(**request.model_dump())

    model_note = (
        points[1]["source"]
        if len(points) > 1
        else "No forecast source available."
    )

    return {
        "track": points,
        "model_note": model_note,
        "severity": [
            {
                "hours_ahead": point["hours_ahead"],
                "wind_kt": point["wind_kt"],
                "label": severity_label(point["wind_kt"]),
            }
            for point in points
        ],
        "disclaimer": (
            "Research prototype. Not an official forecast."
        ),
    }


# ============================================================
# LOCATION RISK
# ============================================================

@app.post("/risk")
def risk(
    request: ForecastRequest,
    target_lat: float = Query(ge=-90, le=90),
    target_lon: float = Query(ge=-180, le=180),
    radius_km: float = Query(default=250, ge=10, le=1000),
):
    track = forecast_track(**request.model_dump())

    return location_risk(
        target_lat,
        target_lon,
        track,
        radius_km,
    )


# ============================================================
# TROPICAL CYCLONE GENESIS SCREENING
# ============================================================

@app.get("/genesis")
def genesis(
    lat: float = Query(ge=-90, le=90),
    lon: float = Query(ge=-180, le=180),
    sst_c: float = Query(
        ge=-2,
        le=40,
        description="Sea-surface temperature in Celsius",
    ),
    shear_kt: float = Query(
        ge=0,
        le=150,
        description="Vertical wind shear in knots",
    ),
    humidity_pct: float = Query(
        ge=0,
        le=100,
        description="Mid-level relative humidity percentage",
    ),
    vorticity_850_s: float = Query(
        description=(
            "850 hPa relative vorticity in s^-1; "
            "sign is hemisphere-dependent"
        ),
    ),
):
    result = genesis_screening(
        sst_c,
        shear_kt,
        humidity_pct,
        vorticity_850_s,
        lat,
    )

    result["location"] = {
        "lat": lat,
        "lon": lon,
    }

    result["forecast_horizon"] = (
        "Not specified: screening only"
    )

    return result
