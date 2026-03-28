"""
FastAPI Backend for Disease Prediction
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, validator
from typing import List, Optional
import numpy as np
import joblib
import json
import os


app = FastAPI(
    title="LifeRisk Disease Prediction API",
    description="Predicts potential future diseases based on lifestyle inputs",
    version="1.0.0"
)

# CORS - allow all origins for development; restrict in production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --------------- Load model at startup ---------------
MODEL = None
DISEASES: List[str] = []

ARTIFACTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "artifacts")

@app.on_event("startup")
def load_model():
    global MODEL, DISEASES
    model_path = os.path.join(ARTIFACTS_DIR, "disease_model.pkl")
    diseases_path = os.path.join(ARTIFACTS_DIR, "diseases.json")
    
    if not os.path.exists(model_path):
        print("WARNING: Model not found. Please run train_model.py first.")
        return
    
    MODEL = joblib.load(model_path)
    with open(diseases_path) as f:
        DISEASES = json.load(f)
    print(f"Model loaded. Predicts {len(DISEASES)} diseases.")


# --------------- Schemas ---------------
class LifestyleInput(BaseModel):
    sleep_hours: float = Field(..., ge=1, le=24, description="Hours of sleep per night")
    diet_type: str = Field(..., description="healthy | moderate | junk")
    steps_per_day: int = Field(..., ge=0, le=100000, description="Average steps per day")
    smoking_status: bool = Field(..., description="True if currently smoking")
    alcohol_use: str = Field(..., description="none | moderate | heavy")
    age: int = Field(..., ge=1, le=120)
    weight: float = Field(..., ge=20, le=300, description="Weight in kg")
    height: float = Field(..., ge=0.5, le=3.0, description="Height in meters")

    @validator("diet_type")
    def validate_diet(cls, v):
        if v not in ("healthy", "moderate", "junk"):
            raise ValueError("diet_type must be 'healthy', 'moderate', or 'junk'")
        return v

    @validator("alcohol_use")
    def validate_alcohol(cls, v):
        if v not in ("none", "moderate", "heavy"):
            raise ValueError("alcohol_use must be 'none', 'moderate', or 'heavy'")
        return v


class DiseaseResult(BaseModel):
    disease: str
    risk_level: str          # Low / Moderate / High / Very High
    probability: float        # 0–1 float for frontend display
    risk_score: int           # 0–100 integer percentage


class PredictionResponse(BaseModel):
    bmi: float
    bmi_category: str
    predictions: List[DiseaseResult]
    high_risk_count: int
    overall_risk: str
    lifestyle_tips: List[str]


# --------------- Helpers ---------------
DIET_MAP = {"healthy": 0, "moderate": 1, "junk": 2}
ALCOHOL_MAP = {"none": 0, "moderate": 1, "heavy": 2}

def bmi_category(bmi: float) -> str:
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Normal weight"
    elif bmi < 30:
        return "Overweight"
    else:
        return "Obese"

def risk_level(prob: float) -> str:
    if prob < 0.25:
        return "Low"
    elif prob < 0.50:
        return "Moderate"
    elif prob < 0.75:
        return "High"
    else:
        return "Very High"

def overall_risk(high_count: int) -> str:
    if high_count == 0:
        return "Low"
    elif high_count <= 2:
        return "Moderate"
    elif high_count <= 5:
        return "High"
    else:
        return "Critical"

def lifestyle_tips(data: LifestyleInput, bmi: float) -> List[str]:
    tips = []
    if data.sleep_hours < 7:
        tips.append("Aim for 7–9 hours of sleep per night to reduce risk of depression, obesity, and cardiovascular disease.")
    if data.diet_type == "junk":
        tips.append("Switch to a balanced diet rich in vegetables, whole grains, and lean proteins to lower diabetes and heart disease risk.")
    elif data.diet_type == "moderate":
        tips.append("Improving your diet quality further can significantly reduce long-term disease risk.")
    if data.steps_per_day < 7500:
        tips.append(f"Increase daily steps to at least 7,500–10,000. You currently average {data.steps_per_day:,} steps.")
    if data.smoking_status:
        tips.append("Quitting smoking is the single most impactful change you can make — it reduces risk of 7+ diseases.")
    if data.alcohol_use == "heavy":
        tips.append("Reducing alcohol consumption to moderate or none drastically lowers liver disease, cancer, and stroke risk.")
    elif data.alcohol_use == "moderate":
        tips.append("Cutting back on alcohol can further reduce cardiovascular and liver disease risk.")
    if bmi > 30:
        tips.append(f"Your BMI of {bmi:.1f} puts you in the Obese range. A 5–10% weight reduction significantly improves health outcomes.")
    elif bmi > 25:
        tips.append(f"Your BMI of {bmi:.1f} is slightly above healthy range. Combining exercise and diet adjustments can help.")
    if not tips:
        tips.append("Excellent lifestyle habits! Maintain your current routine with regular health check-ups.")
    return tips


# --------------- Routes ---------------
@app.get("/")
def root():
    return {"message": "LifeRisk Disease Prediction API", "status": "running", "version": "1.0.0"}


@app.get("/health")
def health():
    return {"status": "healthy", "model_loaded": MODEL is not None}


@app.get("/diseases")
def get_diseases():
    return {"diseases": DISEASES}


@app.post("/predict", response_model=PredictionResponse)
def predict(data: LifestyleInput):
    if MODEL is None:
        raise HTTPException(status_code=503, detail="Model not loaded. Run train_model.py first.")
    
    bmi = round(data.weight / (data.height ** 2), 2)
    
    features = np.array([[
        data.age,
        data.weight,
        data.height,
        bmi,
        data.sleep_hours,
        DIET_MAP[data.diet_type],
        data.steps_per_day,
        int(data.smoking_status),
        ALCOHOL_MAP[data.alcohol_use]
    ]])
    
    # Get probabilities from each sub-classifier
    proba_list = [est.predict_proba(features)[0] for est in MODEL.estimators_]
    
    results = []
    high_risk_count = 0
    
    for i, disease in enumerate(DISEASES):
        classes = MODEL.estimators_[i].classes_
        prob = proba_list[i][list(classes).index(1)] if 1 in classes else 0.0
        rl = risk_level(prob)
        if rl in ("High", "Very High"):
            high_risk_count += 1
        results.append(DiseaseResult(
            disease=disease,
            risk_level=rl,
            probability=round(float(prob), 4),
            risk_score=int(round(prob * 100))
        ))
    
    # Sort: highest risk first
    results.sort(key=lambda x: x.probability, reverse=True)
    
    return PredictionResponse(
        bmi=bmi,
        bmi_category=bmi_category(bmi),
        predictions=results,
        high_risk_count=high_risk_count,
        overall_risk=overall_risk(high_risk_count),
        lifestyle_tips=lifestyle_tips(data, bmi)
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
