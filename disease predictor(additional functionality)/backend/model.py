"""
Disease Risk Prediction Model

Uses a medically-informed scoring system combining:
- BMI-based cardiovascular/metabolic risk
- Lifestyle factor scoring (sleep, diet, activity, smoking, alcohol)
- Age-adjusted risk multipliers
- Disease-specific factor weighting

Each disease has its own risk formula derived from published epidemiological data.
"""

import numpy as np
from typing import List, Dict, Any


DISEASE_CONFIG = {
    "Type 2 Diabetes": {
        "base_rate": 0.10,
        "icon": "🩸",
        "factors": {
            "bmi": {"overweight": 0.15, "obese": 0.30, "severely_obese": 0.45},
            "diet": {"junk": 0.20, "moderate": 0.05, "healthy": -0.10},
            "steps": {"sedentary": 0.15, "low": 0.08, "moderate": 0.0, "active": -0.08},
            "age": {"coeff": 0.004},
            "smoking": {"current": 0.08, "former": 0.03, "never": 0},
            "alcohol": {"heavy": 0.10, "moderate": 0.02, "none": 0},
            "sleep": {"too_little": 0.12, "too_much": 0.08, "normal": 0},
        },
        "prevention_tips": [
            "Reduce refined carbohydrates and sugars",
            "Aim for 150+ min of moderate exercise weekly",
            "Maintain a healthy body weight",
            "Regular blood glucose monitoring after 40",
        ],
    },
    "Cardiovascular Disease": {
        "base_rate": 0.08,
        "icon": "❤️",
        "factors": {
            "bmi": {"overweight": 0.10, "obese": 0.22, "severely_obese": 0.35},
            "diet": {"junk": 0.25, "moderate": 0.05, "healthy": -0.12},
            "steps": {"sedentary": 0.18, "low": 0.10, "moderate": 0.0, "active": -0.10},
            "age": {"coeff": 0.006},
            "smoking": {"current": 0.30, "former": 0.10, "never": 0},
            "alcohol": {"heavy": 0.15, "moderate": -0.02, "none": 0},
            "sleep": {"too_little": 0.10, "too_much": 0.06, "normal": 0},
        },
        "prevention_tips": [
            "Quit smoking — it's the single biggest risk factor",
            "Follow a heart-healthy diet (low saturated fat, more fiber)",
            "Exercise at least 30 minutes most days",
            "Monitor blood pressure and cholesterol regularly",
        ],
    },
    "Hypertension": {
        "base_rate": 0.12,
        "icon": "🔴",
        "factors": {
            "bmi": {"overweight": 0.12, "obese": 0.25, "severely_obese": 0.38},
            "diet": {"junk": 0.18, "moderate": 0.05, "healthy": -0.08},
            "steps": {"sedentary": 0.12, "low": 0.06, "moderate": 0.0, "active": -0.06},
            "age": {"coeff": 0.005},
            "smoking": {"current": 0.12, "former": 0.05, "never": 0},
            "alcohol": {"heavy": 0.20, "moderate": 0.05, "none": 0},
            "sleep": {"too_little": 0.08, "too_much": 0.04, "normal": 0},
        },
        "prevention_tips": [
            "Reduce sodium intake below 2300mg/day",
            "Limit alcohol consumption",
            "Practice stress management (meditation, yoga)",
            "Increase potassium through fruits and vegetables",
        ],
    },
    "Obesity-Related Complications": {
        "base_rate": 0.05,
        "icon": "⚖️",
        "factors": {
            "bmi": {"overweight": 0.20, "obese": 0.40, "severely_obese": 0.55},
            "diet": {"junk": 0.25, "moderate": 0.08, "healthy": -0.15},
            "steps": {"sedentary": 0.20, "low": 0.10, "moderate": 0.0, "active": -0.12},
            "age": {"coeff": 0.002},
            "smoking": {"current": 0.05, "former": 0.02, "never": 0},
            "alcohol": {"heavy": 0.12, "moderate": 0.04, "none": 0},
            "sleep": {"too_little": 0.15, "too_much": 0.10, "normal": 0},
        },
        "prevention_tips": [
            "Create a caloric deficit of 500–750 kcal/day for gradual weight loss",
            "Eat more whole foods, fiber, and lean proteins",
            "Track daily steps and increase by 1000 steps each week",
            "Consult a registered dietitian for personalized guidance",
        ],
    },
    "Sleep Disorders": {
        "base_rate": 0.08,
        "icon": "😴",
        "factors": {
            "bmi": {"overweight": 0.08, "obese": 0.15, "severely_obese": 0.25},
            "diet": {"junk": 0.10, "moderate": 0.02, "healthy": -0.05},
            "steps": {"sedentary": 0.08, "low": 0.04, "moderate": 0.0, "active": -0.05},
            "age": {"coeff": 0.003},
            "smoking": {"current": 0.10, "former": 0.04, "never": 0},
            "alcohol": {"heavy": 0.18, "moderate": 0.06, "none": 0},
            "sleep": {"too_little": 0.30, "too_much": 0.20, "normal": -0.05},
        },
        "prevention_tips": [
            "Maintain a consistent sleep schedule (same time daily)",
            "Avoid screens 1 hour before bedtime",
            "Limit caffeine after 2 PM",
            "Keep bedroom cool, dark, and quiet",
        ],
    },
    "Chronic Respiratory Disease": {
        "base_rate": 0.05,
        "icon": "🫁",
        "factors": {
            "bmi": {"overweight": 0.06, "obese": 0.12, "severely_obese": 0.18},
            "diet": {"junk": 0.08, "moderate": 0.02, "healthy": -0.05},
            "steps": {"sedentary": 0.10, "low": 0.05, "moderate": 0.0, "active": -0.08},
            "age": {"coeff": 0.004},
            "smoking": {"current": 0.45, "former": 0.18, "never": 0},
            "alcohol": {"heavy": 0.06, "moderate": 0.01, "none": 0},
            "sleep": {"too_little": 0.06, "too_much": 0.03, "normal": 0},
        },
        "prevention_tips": [
            "Stop smoking — it's the primary cause of COPD",
            "Avoid exposure to air pollutants and dust",
            "Exercise regularly to strengthen respiratory muscles",
            "Get annual flu and pneumonia vaccinations",
        ],
    },
    "Non-Alcoholic Fatty Liver Disease": {
        "base_rate": 0.06,
        "icon": "🫀",
        "factors": {
            "bmi": {"overweight": 0.14, "obese": 0.28, "severely_obese": 0.40},
            "diet": {"junk": 0.22, "moderate": 0.06, "healthy": -0.10},
            "steps": {"sedentary": 0.14, "low": 0.07, "moderate": 0.0, "active": -0.08},
            "age": {"coeff": 0.003},
            "smoking": {"current": 0.05, "former": 0.02, "never": 0},
            "alcohol": {"heavy": 0.35, "moderate": 0.10, "none": 0},
            "sleep": {"too_little": 0.08, "too_much": 0.05, "normal": 0},
        },
        "prevention_tips": [
            "Eliminate or significantly reduce alcohol intake",
            "Avoid high-fructose corn syrup and processed foods",
            "Lose 5–10% of body weight if overweight",
            "Regular liver function tests after age 40",
        ],
    },
    "Depression & Anxiety": {
        "base_rate": 0.12,
        "icon": "🧠",
        "factors": {
            "bmi": {"overweight": 0.06, "obese": 0.12, "severely_obese": 0.16},
            "diet": {"junk": 0.15, "moderate": 0.04, "healthy": -0.08},
            "steps": {"sedentary": 0.18, "low": 0.10, "moderate": 0.0, "active": -0.12},
            "age": {"coeff": 0.001},
            "smoking": {"current": 0.12, "former": 0.06, "never": 0},
            "alcohol": {"heavy": 0.25, "moderate": 0.05, "none": 0},
            "sleep": {"too_little": 0.25, "too_much": 0.18, "normal": -0.05},
        },
        "prevention_tips": [
            "Exercise at least 30 minutes daily — proven antidepressant effect",
            "Prioritize 7–9 hours of quality sleep",
            "Build and maintain social connections",
            "Consider mindfulness, CBT therapy, or professional counseling",
        ],
    },
}


def compute_bmi(weight_kg: float, height_cm: float) -> tuple:
    h = height_cm / 100
    bmi = weight_kg / (h * h)
    if bmi < 18.5:
        cat = "underweight"
    elif bmi < 25:
        cat = "normal"
    elif bmi < 30:
        cat = "overweight"
    elif bmi < 35:
        cat = "obese"
    else:
        cat = "severely_obese"
    return round(bmi, 1), cat


def classify_sleep(hours: float) -> str:
    if hours < 6:
        return "too_little"
    elif hours > 9:
        return "too_much"
    return "normal"


def classify_steps(steps: int) -> str:
    if steps < 3000:
        return "sedentary"
    elif steps < 6000:
        return "low"
    elif steps < 10000:
        return "moderate"
    return "active"


def get_risk_level(prob: float) -> str:
    if prob < 0.15:
        return "Low"
    elif prob < 0.30:
        return "Moderate"
    elif prob < 0.50:
        return "High"
    return "Very High"


def get_contributing_factors(data, bmi_cat: str, sleep_cat: str, steps_cat: str, disease_cfg: dict) -> List[str]:
    factors = []
    fw = disease_cfg["factors"]

    if bmi_cat in ("obese", "severely_obese"):
        factors.append(f"High BMI ({bmi_cat.replace('_', ' ')})")
    elif bmi_cat == "overweight":
        factors.append("Overweight BMI")

    if data.diet_type == "junk" and fw["diet"]["junk"] > 0.12:
        factors.append("Poor diet quality")
    if steps_cat in ("sedentary", "low") and fw["steps"].get(steps_cat, 0) > 0.05:
        factors.append("Insufficient physical activity")
    if data.smoking_status == "current" and fw["smoking"]["current"] > 0.05:
        factors.append("Active smoking")
    if data.alcohol_use == "heavy" and fw["alcohol"]["heavy"] > 0.08:
        factors.append("Heavy alcohol use")
    if sleep_cat == "too_little" and fw["sleep"]["too_little"] > 0.08:
        factors.append("Insufficient sleep")
    elif sleep_cat == "too_much" and fw["sleep"].get("too_much", 0) > 0.08:
        factors.append("Excessive sleep duration")
    if data.age > 45:
        factors.append("Age over 45")

    return factors if factors else ["Baseline population risk"]


def predict_diseases(data) -> dict:
    bmi, bmi_cat = compute_bmi(data.weight, data.height)
    sleep_cat = classify_sleep(data.sleep_hours)
    steps_cat = classify_steps(data.steps_per_day)

    results = []
    total_risk = 0.0

    for disease_name, cfg in DISEASE_CONFIG.items():
        p = cfg["base_rate"]
        fw = cfg["factors"]

        # BMI contribution
        p += fw["bmi"].get(bmi_cat, 0)

        # Diet
        p += fw["diet"].get(data.diet_type, 0)

        # Steps
        p += fw["steps"].get(steps_cat, 0)

        # Age (linear increase)
        p += fw["age"]["coeff"] * max(0, data.age - 20)

        # Smoking
        p += fw["smoking"].get(data.smoking_status, 0)

        # Alcohol
        p += fw["alcohol"].get(data.alcohol_use, 0)

        # Sleep
        p += fw["sleep"].get(sleep_cat, 0)

        # Clamp to [0.01, 0.95]
        p = float(np.clip(p, 0.01, 0.95))
        total_risk += p

        contributing = get_contributing_factors(data, bmi_cat, sleep_cat, steps_cat, cfg)

        results.append({
            "disease": disease_name,
            "risk_level": get_risk_level(p),
            "probability": round(p, 3),
            "contributing_factors": contributing,
            "prevention_tips": cfg["prevention_tips"],
        })

    # Sort by probability descending
    results.sort(key=lambda x: x["probability"], reverse=True)

    # Health score: 100 = perfect, scaled by average normalized risk
    avg_risk = total_risk / len(DISEASE_CONFIG)
    health_score = round(max(0, min(100, 100 - (avg_risk * 120))), 1)

    if health_score >= 80:
        risk_summary = "Your lifestyle shows strong health indicators. Keep up the great habits!"
    elif health_score >= 60:
        risk_summary = "Moderate risk detected. Targeted lifestyle changes can significantly improve outcomes."
    elif health_score >= 40:
        risk_summary = "Several elevated risk factors identified. Consider consulting a healthcare provider soon."
    else:
        risk_summary = "High overall risk detected. Medical consultation and immediate lifestyle changes are strongly recommended."

    # Lifestyle insights
    insights = []
    if data.sleep_hours < 6:
        insights.append(f"You sleep only {data.sleep_hours}h/night — below the recommended 7–9 hours. This increases risk for diabetes, heart disease, and depression.")
    if data.diet_type == "junk":
        insights.append("A junk food diet is one of the strongest predictors of metabolic and cardiovascular disease. Switching to moderate diet alone can cut risk by 15–25%.")
    if data.steps_per_day < 5000:
        insights.append(f"At {data.steps_per_day:,} steps/day you're largely sedentary. Even reaching 7,500 steps/day reduces all-cause mortality by ~16%.")
    if data.smoking_status == "current":
        insights.append("Smoking is the #1 preventable cause of disease worldwide — it affects nearly every organ system.")
    if data.alcohol_use == "heavy":
        insights.append("Heavy alcohol use is linked to liver disease, cancer, heart disease, and mental health disorders.")
    if bmi >= 30:
        insights.append(f"Your BMI of {bmi} falls in the {bmi_cat.replace('_', ' ')} range. Reducing weight by 5–10% produces dramatic health improvements.")
    if not insights:
        insights.append("Your overall lifestyle habits are solid! Focus on consistency and preventive check-ups.")

    return {
        "bmi": bmi,
        "bmi_category": bmi_cat.replace("_", " ").title(),
        "overall_health_score": health_score,
        "risk_summary": risk_summary,
        "diseases": results,
        "lifestyle_insights": insights,
    }
