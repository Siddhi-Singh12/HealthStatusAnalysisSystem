# 🧬 LifeRisk.AI — Disease Prediction System

A full-stack ML application that predicts 10 potential diseases based on user lifestyle inputs.

---

## 📁 Project Structure

```
disease_predictor/
├── model/
│   └── train_model.py       # ML model training (Random Forest)
├── backend/
│   └── main.py              # FastAPI REST API
├── frontend/
│   └── LifeRiskApp.jsx      # React frontend component
├── artifacts/
│   ├── disease_model.pkl    # Trained model (generated)
│   └── diseases.json        # Disease labels (generated)
└── requirements.txt
```

---

## 🚀 Setup & Run

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Train the ML Model
```bash
python model/train_model.py
```
This generates `artifacts/disease_model.pkl` and `artifacts/diseases.json`.

### 3. Start the FastAPI Backend
```bash
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

API docs available at: http://localhost:8000/docs

### 4. Use the React Frontend
Drop `LifeRiskApp.jsx` into your React project and render `<App />`.

---

## 🔌 API Endpoints

### `POST /predict`
**Request Body:**
```json
{
  "sleep_hours": 6.5,
  "diet_type": "junk",
  "steps_per_day": 3000,
  "smoking_status": true,
  "alcohol_use": "moderate",
  "age": 45,
  "weight": 88,
  "height": 1.75
}
```

**Response:**
```json
{
  "bmi": 28.7,
  "bmi_category": "Overweight",
  "overall_risk": "High",
  "high_risk_count": 4,
  "predictions": [
    { "disease": "Hypertension", "risk_level": "High", "probability": 0.72, "risk_score": 72 },
    ...
  ],
  "lifestyle_tips": [
    "Quitting smoking is the single most impactful change..."
  ]
}
```

### `GET /diseases` — List all tracked diseases  
### `GET /health` — Health check  
### `GET /docs` — Swagger UI  

---

## 🧠 ML Model Details

| Property | Value |
|----------|-------|
| Algorithm | Random Forest (MultiOutputClassifier) |
| Estimators | 200 trees |
| Output | Binary prediction for 10 diseases |
| Training data | 10,000 synthetic samples with domain-calibrated probabilities |

### Input Features
| Feature | Type | Range |
|---------|------|-------|
| age | int | 1–120 |
| weight | float | kg |
| height | float | meters |
| bmi | float | computed |
| sleep_hours | float | 1–24 |
| diet_type | int | 0=healthy, 1=moderate, 2=junk |
| steps_per_day | int | 0–100,000 |
| smoking | int | 0/1 |
| alcohol | int | 0=none, 1=moderate, 2=heavy |

### Predicted Diseases
1. Type 2 Diabetes
2. Hypertension
3. Obesity
4. Cardiovascular Disease
5. Lung Cancer
6. Liver Disease
7. Sleep Apnea
8. Depression & Anxiety
9. Osteoporosis
10. Stroke

---

## ⚠️ Disclaimer
This tool is for educational/informational purposes only. It is not a substitute for professional medical advice, diagnosis, or treatment.
