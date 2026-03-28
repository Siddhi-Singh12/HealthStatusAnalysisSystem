"""
Disease Prediction ML Model
Run this file first to generate the trained model.
Place this file in the same folder as main.py.

Usage:
    python train_model.py
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.multioutput import MultiOutputClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import joblib
import json
import os

# Artifacts saved in the same directory as this script
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ARTIFACTS_DIR = os.path.join(BASE_DIR, "artifacts")

DISEASES = [
    "Type 2 Diabetes",
    "Hypertension",
    "Obesity",
    "Cardiovascular Disease",
    "Lung Cancer",
    "Liver Disease",
    "Sleep Apnea",
    "Depression & Anxiety",
    "Osteoporosis",
    "Stroke"
]


def generate_synthetic_data(n_samples=10000):
    np.random.seed(42)
    data, labels = [], []

    for _ in range(n_samples):
        age           = np.random.randint(18, 80)
        weight        = np.random.uniform(40, 150)
        height        = np.random.uniform(1.40, 2.10)
        bmi           = weight / (height ** 2)
        sleep_hours   = np.random.uniform(3, 12)
        diet_type     = np.random.choice([0, 1, 2], p=[0.3, 0.4, 0.3])
        steps_per_day = np.random.randint(500, 20000)
        smoking       = np.random.choice([0, 1], p=[0.7, 0.3])
        alcohol       = np.random.choice([0, 1, 2], p=[0.5, 0.35, 0.15])

        disease_probs = []

        p = 0.05 + (bmi > 30)*0.25 + (age > 45)*0.15 + (diet_type == 2)*0.20 + (steps_per_day < 3000)*0.10
        disease_probs.append(int(np.random.random() < min(p, 0.95)))

        p = 0.05 + (age > 50)*0.20 + (bmi > 28)*0.15 + smoking*0.15 + (alcohol == 2)*0.15 + (steps_per_day < 4000)*0.10
        disease_probs.append(int(np.random.random() < min(p, 0.95)))

        p = (bmi > 30)*0.70 + (diet_type == 2)*0.25 + (steps_per_day < 3000)*0.15 - (steps_per_day > 10000)*0.20
        disease_probs.append(int(np.random.random() < min(max(p, 0.01), 0.95)))

        p = 0.03 + (age > 55)*0.25 + smoking*0.20 + (bmi > 30)*0.15 + (steps_per_day < 3000)*0.10 + (diet_type == 2)*0.10
        disease_probs.append(int(np.random.random() < min(p, 0.95)))

        p = 0.01 + smoking*0.45 + (age > 50)*0.10
        disease_probs.append(int(np.random.random() < min(p, 0.95)))

        p = 0.02 + (alcohol == 2)*0.40 + (alcohol == 1)*0.10 + (bmi > 30)*0.10 + (diet_type == 2)*0.10
        disease_probs.append(int(np.random.random() < min(p, 0.95)))

        p = 0.03 + (bmi > 30)*0.30 + (sleep_hours < 6)*0.20 + (age > 40)*0.10 + smoking*0.10
        disease_probs.append(int(np.random.random() < min(p, 0.95)))

        p = 0.05 + (sleep_hours < 6)*0.30 + (steps_per_day < 3000)*0.15 + smoking*0.10 + (alcohol == 2)*0.15
        disease_probs.append(int(np.random.random() < min(p, 0.95)))

        p = 0.02 + (age > 55)*0.20 + (steps_per_day < 2000)*0.15 + (diet_type == 2)*0.10 + smoking*0.10
        disease_probs.append(int(np.random.random() < min(p, 0.95)))

        p = 0.01 + (age > 60)*0.20 + smoking*0.15 + (bmi > 30)*0.10 + (alcohol == 2)*0.10
        disease_probs.append(int(np.random.random() < min(p, 0.95)))

        data.append([age, weight, height, bmi, sleep_hours, diet_type, steps_per_day, smoking, alcohol])
        labels.append(disease_probs)

    X = pd.DataFrame(data, columns=["age", "weight", "height", "bmi", "sleep_hours",
                                     "diet_type", "steps_per_day", "smoking", "alcohol"])
    y = pd.DataFrame(labels, columns=DISEASES)
    return X, y


def train_model():
    print("Generating synthetic training data...")
    X, y = generate_synthetic_data(10000)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    print("Training Random Forest model (this may take ~30 seconds)...")
    base_clf = RandomForestClassifier(n_estimators=200, max_depth=12, random_state=42, n_jobs=-1)
    model = MultiOutputClassifier(base_clf)
    model.fit(X_train, y_train)

    print("Evaluating...")
    y_pred = model.predict(X_test)
    for i, disease in enumerate(DISEASES):
        preds = [p[i] for p in y_pred]
        report = classification_report(y_test.iloc[:, i], preds, zero_division=0)
        print(f"\n{disease}:\n{report}")

    os.makedirs(ARTIFACTS_DIR, exist_ok=True)
    model_path = os.path.join(ARTIFACTS_DIR, "disease_model.pkl")
    diseases_path = os.path.join(ARTIFACTS_DIR, "diseases.json")

    joblib.dump(model, model_path)
    with open(diseases_path, "w") as f:
        json.dump(DISEASES, f)

    print(f"\n✅ Model saved to: {model_path}")
    print(f"✅ Diseases saved to: {diseases_path}")


if __name__ == "__main__":
    train_model()
