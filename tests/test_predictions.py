import os

def register_and_login(client):
    client.post("/auth/register", data={
        "name": "Farmer Chidi", "email": "chidi@farm.com",
        "password": "Password1!", "confirm_password": "Password1!"
    })
    client.post("/auth/login", data={"email": "chidi@farm.com", "password": "Password1!"})

def test_predict_requires_login(client):
    rv = client.get("/predict/", follow_redirects=True)
    assert b"Login" in rv.data

def test_predict_returns_result(client):
    register_and_login(client)
    rv = client.post("/predict/", data={
        "crop_type": "maize", "seed_cost": "10000", "fertilizer_cost": "6000",
        "labor_cost": "20000", "irrigation_cost": "4000",
        "transport_cost": "3000", "farm_size": "5.0",
    }, follow_redirects=True)
    assert rv.status_code == 200
    assert b"Predicted Revenue" in rv.data

def test_predict_stores_model_tier(client, app):
    register_and_login(client)
    client.post("/predict/", data={
        "crop_type": "maize", "seed_cost": "10000", "fertilizer_cost": "6000",
        "labor_cost": "20000", "irrigation_cost": "4000",
        "transport_cost": "3000", "farm_size": "5.0",
    })
    from app.models.prediction import Prediction
    with app.app_context():
        p = Prediction.query.first()
        assert p is not None
        assert p.model_used in ("personal", "community", "baseline")
