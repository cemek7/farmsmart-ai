from datetime import date
from app.models.expense import Expense
from app.models.income import Income
from app.extensions import db

def register_and_login(client):
    client.post("/auth/register", data={
        "name": "Farmer Emeka", "email": "emeka@farm.com",
        "password": "Password1!", "confirm_password": "Password1!"
    })
    client.post("/auth/login", data={"email": "emeka@farm.com", "password": "Password1!"})

def get_user_id(app):
    from app.models.user import User
    with app.app_context():
        return User.query.first().id

def test_dashboard_requires_login(client):
    rv = client.get("/", follow_redirects=True)
    assert b"Login" in rv.data

def test_dashboard_shows_totals(client, app):
    register_and_login(client)
    uid = get_user_id(app)
    with app.app_context():
        e = Expense(user_id=uid, crop_type="Maize",
                    seed_cost=5000, fertilizer_cost=3000, labor_cost=10000,
                    irrigation_cost=2000, transport_cost=1500, other_cost=500,
                    farm_size=2.5, date=date(2026, 4, 1))
        i = Income(user_id=uid, crop_type="Maize",
                   amount=40000, quantity=2000, date=date(2026, 5, 1))
        db.session.add_all([e, i])
        db.session.commit()
    rv = client.get("/")
    assert rv.status_code == 200
    assert b"22,000" in rv.data or b"22000" in rv.data
    assert b"40,000" in rv.data or b"40000" in rv.data

def test_dashboard_shows_net_profit(client, app):
    register_and_login(client)
    uid = get_user_id(app)
    with app.app_context():
        e = Expense(user_id=uid, crop_type="Maize",
                    seed_cost=5000, fertilizer_cost=3000, labor_cost=10000,
                    irrigation_cost=2000, transport_cost=1500, other_cost=500,
                    farm_size=2.5, date=date(2026, 4, 1))
        i = Income(user_id=uid, crop_type="Maize",
                   amount=40000, quantity=2000, date=date(2026, 5, 1))
        db.session.add_all([e, i])
        db.session.commit()
    rv = client.get("/")
    assert b"18,000" in rv.data or b"18000" in rv.data
