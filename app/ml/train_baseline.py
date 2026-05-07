import os
import sys
import joblib
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score

# Add project root to path so this runs standalone: python app/ml/train_baseline.py
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from app.ml.baseline_data import load

MODELS_DIR = os.path.join(os.path.dirname(__file__), "models")
FEATURE_COLS = [
    "seed_cost", "fertilizer_cost", "labor_cost",
    "irrigation_cost", "transport_cost", "farm_size", "crop_type_encoded"
]


def train():
    df = load()
    X = df[FEATURE_COLS].values
    y = df["revenue"].values

    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
    model = RandomForestRegressor(n_estimators=200, random_state=42, n_jobs=-1)
    model.fit(X_tr, y_tr)

    score = r2_score(y_te, model.predict(X_te))
    print(f"Baseline R²: {score:.4f}")

    os.makedirs(MODELS_DIR, exist_ok=True)
    out = os.path.join(MODELS_DIR, "baseline.joblib")
    joblib.dump(model, out)
    print(f"Saved → {out}")
    return score


if __name__ == "__main__":
    train()
