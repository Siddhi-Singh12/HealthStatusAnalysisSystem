from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List
import numpy as np
from model import predict_diseases

app = FastAPI(title="Disease Predictor API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class LifestyleInput(BaseModel):
    age: float = Field(..., ge=1, le=120, description="Age in years")
    weight: float = Field(..., ge=1, le=500, description="Weight in kg")
    height: float = Field(..., ge=50, le=300, description="Height in cm")
    sleep_hours: float = Field(..., ge=1, le=24, description="Sleep hours per day")
    diet_type: str = Field(..., description="healthy | moderate | junk")
    steps_per_day: int = Field(..., ge=0, le=100000, description="Steps per day")
    smoking_status: str = Field(..., description="never | former | current")
    alcohol_use: str = Field(..., description="none | moderate | heavy")

class DiseaseRisk(BaseModel):
    disease: str
    risk_level: str
    probability: float
    contributing_factors: List[str]
    prevention_tips: List[str]

class PredictionResponse(BaseModel):
    bmi: float
    bmi_category: str
    overall_health_score: float
    risk_summary: str
    diseases: List[DiseaseRisk]
    lifestyle_insights: List[str]

@app.post("/predict", response_model=PredictionResponse)
def predict(data: LifestyleInput):
    return predict_diseases(data)

@app.get("/health")
def health():
    return {"status": "ok"}
