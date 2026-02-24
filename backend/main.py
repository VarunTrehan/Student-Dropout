from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any, Dict
import tempfile

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .db.mongo import get_database
from .interventions import suggest_interventions
from .ml.model_service import model_service
from .schemas import (
    HealthResponse,
    PredictRequest,
    PredictResponse,
    FeatureContribution,
    InterventionSuggestion,
    TrainResult,
)


app = FastAPI(
    title="Adaptive Student Dropout Prediction API",
    version="1.0.0",
    description="FastAPI backend serving a deep learning model for student dropout risk prediction.",
)

# Allow local dev frontend and common ports.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    """Basic health check with model status."""
    model_loaded = model_service.model is not None
    return HealthResponse(status="ok", model_loaded=model_loaded, timestamp=datetime.utcnow())


@app.post("/predict", response_model=PredictResponse)
async def predict(payload: PredictRequest) -> PredictResponse:
    """
    Predict dropout risk for a single student.
    """
    try:
        features = payload.model_dump(exclude={"student_id"})
        risk_level, probability, contrib = model_service.predict_single(features)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"Prediction failed: {exc}") from exc

    feature_contributions = [
        FeatureContribution(feature=name, contribution=value)
        for name, value in contrib.items()
    ]

    suggestions = suggest_interventions(risk_level)
    intervention = InterventionSuggestion(risk_level=risk_level, suggestions=suggestions)

    # Log prediction to MongoDB for history and analytics.
    db = get_database()
    doc: Dict[str, Any] = {
        "student_id": payload.student_id,
        "features": features,
        "risk_level": risk_level,
        "probability": probability,
        "feature_contributions": contrib,
        "interventions": suggestions,
        "created_at": datetime.utcnow(),
    }
    await db["predictions"].insert_one(doc)

    return PredictResponse(
        risk_level=risk_level,
        probability=probability,
        feature_contributions=feature_contributions,
        interventions=intervention,
    )


@app.post("/train", response_model=TrainResult)
async def train_model(file: UploadFile = File(...)) -> TrainResult:
    """
    Retrain (continue training) the existing model with a new CSV dataset.

    The CSV must contain all feature columns and the target column `dropout_risk`.
    """
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are supported for training.")

    tmp_path: Path | None = None
    try:
        contents = await file.read()
        tmp_dir = Path(tempfile.gettempdir())
        tmp_dir.mkdir(parents=True, exist_ok=True)
        tmp_path = tmp_dir / f"training_{datetime.utcnow().timestamp()}.csv"
        tmp_path.write_bytes(contents)

        metrics = model_service.continue_training(tmp_path)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"Training failed: {exc}") from exc
    finally:
        if tmp_path is not None:
            try:
                if tmp_path.exists():
                    tmp_path.unlink()
            except Exception:
                # Non-critical cleanup failure.
                pass

    # Persist training log in MongoDB.
    db = get_database()
    await db["training_logs"].insert_one(
        {
            "filename": file.filename,
            "epochs": metrics.get("epochs"),
            "history": metrics.get("history"),
            "created_at": datetime.utcnow(),
        }
    )

    return TrainResult(
        message="Model retrained successfully with new data.",
        epochs=metrics.get("epochs", 0),
        history=metrics.get("history", {}),
    )


@app.exception_handler(Exception)
async def generic_exception_handler(_, exc: Exception) -> JSONResponse:
    """
    Fallback error handler to avoid leaking internal tracebacks to clients.
    """
    return JSONResponse(
        status_code=500,
        content={"detail": f"Internal server error: {exc.__class__.__name__}"},
    )

