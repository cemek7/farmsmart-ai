import os
import joblib
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split

MODELS_DIR = os.path.join(os.path.dirname(__file__), "models")
FEATURE_COLS = [
    "seed_cost", "fertilizer_cost", "labor_cost",
    "irrigation_cost", "transport_cost", "farm_size", "crop_type_encoded"
]
CROP_ENCODER = {"maize": 0, "rice": 1, "cassava": 2, "yam": 3, "tomato": 4}
MIN_PAIRS = 5


def _get_pairs(user_id=None):
    """Pull paired (expense, income) records from DB. user_id=None means all users."""
    from app.models.income import Income
    from app.models.expense import Expense
    from app.extensions import db

    query = Income.query.filter(Income.expense_id.isnot(None))
    if user_id is not None:
        query = query.filter_by(user_id=user_id)

    rows = []
    for inc in query.all():
        exp = db.session.get(Expense, inc.expense_id)
        if exp is None:
            continue
        rows.append({
            "seed_cost": exp.seed_cost,
            "fertilizer_cost": exp.fertilizer_cost,
            "labor_cost": exp.labor_cost,
            "irrigation_cost": exp.irrigation_cost,
            "transport_cost": exp.transport_cost,
            "farm_size": exp.farm_size,
            "crop_type_encoded": CROP_ENCODER.get(exp.crop_type.lower(), 0),
            "revenue": inc.amount,
        })
    return rows


def _train_and_save(rows, model_path):
    X = np.array([[r[c] for c in FEATURE_COLS] for r in rows])
    y = np.array([r["revenue"] for r in rows])

    if len(rows) >= 10:
        X_tr, _, y_tr, _ = train_test_split(X, y, test_size=0.2, random_state=42)
    else:
        X_tr, y_tr = X, y

    model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
    model.fit(X_tr, y_tr)
    os.makedirs(MODELS_DIR, exist_ok=True)
    joblib.dump(model, model_path)

    # Evict cached entry so next prediction loads the fresh model
    from .predict import _cache
    _cache.pop(model_path, None)


def maybe_retrain_user(user_id):
    """Called after each income record save. Retrains personal + community models if enough data."""
    rows = _get_pairs(user_id=user_id)
    if len(rows) >= MIN_PAIRS:
        _train_and_save(rows, os.path.join(MODELS_DIR, f"user_{user_id}.joblib"))

    all_rows = _get_pairs(user_id=None)
    if len(all_rows) >= MIN_PAIRS:
        _train_and_save(all_rows, os.path.join(MODELS_DIR, "community.joblib"))
