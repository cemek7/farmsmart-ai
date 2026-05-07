import os, sys, subprocess, pytest

BASELINE_PATH = os.path.join("app", "ml", "models", "baseline.joblib")

def test_train_baseline_script_produces_model():
    result = subprocess.run(
        [sys.executable, "app/ml/train_baseline.py"],
        capture_output=True, text=True
    )
    assert result.returncode == 0, result.stderr
    assert os.path.exists(BASELINE_PATH)

def test_baseline_predicts_positive_revenue():
    import joblib, numpy as np
    model = joblib.load(BASELINE_PATH)
    # Typical Nigerian smallholder maize season (2 ha)
    X = np.array([[8000, 5000, 15000, 3000, 2000, 2.0, 0]])
    revenue = model.predict(X)[0]
    assert revenue > 0
    assert revenue < 5_000_000
