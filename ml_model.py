"""
ml_model.py
Trains a RandomForestClassifier to predict benefactor likelihood.
Exposes: train_model(), predict_benefactor(), calculate_impact_score()
"""

import pandas as pd
import numpy as np
import joblib
import os
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
from sklearn.preprocessing import MinMaxScaler

MODEL_PATH = "backend/model.pkl"
SCALER_PATH = "backend/scaler.pkl"
FEATURES = ["years_since_graduation", "job_level", "engagement_score",
            "mentorship_hours", "volunteer_activity", "donation_history"]


def calculate_impact_score(record: dict) -> float:
    """
    Impact Score formula (0–1):
      0.30 * engagement_score
    + 0.25 * mentorship_hours  (normalised / 100)
    + 0.20 * job_level         (normalised / 9)
    + 0.15 * donation_history  (normalised / 10)
    + 0.10 * volunteer_activity (normalised / 50)
    """
    score = (
        0.30 * record.get("engagement_score", 0) +
        0.25 * min(record.get("mentorship_hours", 0), 100) / 100 +
        0.20 * min(record.get("job_level", 1), 9) / 9 +
        0.15 * min(record.get("donation_history", 0), 10) / 10 +
        0.10 * min(record.get("volunteer_activity", 0), 50) / 50
    )
    return round(float(np.clip(score, 0, 1)), 4)


def train_model(dataset_path="data/alumni_dataset.csv"):
    df = pd.read_csv(dataset_path)
    X = df[FEATURES]
    y = df["benefactor_label"]

    scaler = MinMaxScaler()
    X_scaled = scaler.fit_transform(X)

    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled, y, test_size=0.2, random_state=42, stratify=y
    )

    clf = RandomForestClassifier(
        n_estimators=200, max_depth=8, random_state=42, n_jobs=-1
    )
    clf.fit(X_train, y_train)

    y_pred = clf.predict(X_test)
    print("=== Model Evaluation ===")
    print(classification_report(y_test, y_pred))

    os.makedirs("backend", exist_ok=True)
    joblib.dump(clf, MODEL_PATH)
    joblib.dump(scaler, SCALER_PATH)
    print(f"✅ Model saved to {MODEL_PATH}")
    return clf, scaler


def load_model():
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError("Model not found. Run train_model() first.")
    clf = joblib.load(MODEL_PATH)
    scaler = joblib.load(SCALER_PATH)
    return clf, scaler


def predict_benefactor(record: dict) -> dict:
    """
    Given a dict with feature keys, return benefactor_probability and impact_score.
    """
    clf, scaler = load_model()
    row = pd.DataFrame([[record.get(f, 0) for f in FEATURES]], columns=FEATURES)
    row_scaled = scaler.transform(row)
    prob = clf.predict_proba(row_scaled)[0][1]
    impact = calculate_impact_score(record)
    return {
        "benefactor_probability": round(float(prob), 4),
        "impact_score": impact,
        "prediction": "Likely Benefactor" if prob >= 0.5 else "Unlikely Benefactor",
    }


if __name__ == "__main__":
    train_model()
