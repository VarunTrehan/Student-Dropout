from __future__ import annotations

from datetime import datetime
from typing import Dict, List, Optional

from pydantic import BaseModel, Field


class StudentFeatures(BaseModel):
    attendance: float = Field(..., ge=0.0, le=1.0)
    grades: float = Field(..., ge=0.0, le=1.0)
    assignment_submission_rate: float = Field(..., ge=0.0, le=1.0)
    engagement: float = Field(..., ge=0.0, le=1.0)
    socio_econ: float = Field(..., ge=0.0, le=1.0)


class PredictRequest(StudentFeatures):
    student_id: Optional[str] = Field(None, description="Optional identifier for the student.")


class FeatureContribution(BaseModel):
    feature: str
    contribution: float


class InterventionSuggestion(BaseModel):
    risk_level: str
    suggestions: List[str]


class PredictResponse(BaseModel):
    risk_level: str
    probability: float
    feature_contributions: List[FeatureContribution]
    interventions: InterventionSuggestion


class TrainResult(BaseModel):
    message: str
    epochs: int
    history: Dict[str, List[float]]


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    timestamp: datetime

