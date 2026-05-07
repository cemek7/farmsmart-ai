from datetime import date
from app.models.expense import Expense
from app.extensions import db

def register_and_login(client):
    client.post("/auth/register", data={
        "name": "Farmer Joe", "email": "joe@farm.com",
        "password": "Password1!", "confirm_password": "Password1!"
    })
    client.post("/auth/login", data={"email": "joe@farm.com", "password": "Password1!"})

def test_expense_list_requires_login(client):
    rv = client.get("/expenses/", follow_redirects=True)
    assert b"Login" in rv.data

def test_add_expense(client):
    register_and_login(client)
    rv = client.post("/expenses/add", data={
        "crop_type": "Maize", "seed_cost": "5000", "fertilizer_cost": "3000",
        "labor_cost": "10000", "irrigation_cost": "2000", "transport_cost": "1500",
        "other_cost": "500", "farm_size": "2.5", "date": "2026-04-01"
    }, follow_redirects=True)
    assert rv.status_code == 200
    assert b"Maize" in rv.data

def test_edit_expense(client, app):
    register_and_login(client)
    client.post("/expenses/add", data={
        "crop_type": "Rice", "seed_cost": "4000", "fertilizer_cost": "2000",
        "labor_cost": "8000", "irrigation_cost": "1000", "transport_cost": "1000",
        "other_cost": "0", "farm_size": "1.5", "date": "2026-04-01"
    })
    with app.app_context():
        expense_id = Expense.query.first().id
    rv = client.post(f"/expenses/edit/{expense_id}", data={
        "crop_type": "Rice Updated", "seed_cost": "5000", "fertilizer_cost": "2000",
        "labor_cost": "8000", "irrigation_cost": "1000", "transport_cost": "1000",
        "other_cost": "0", "farm_size": "1.5", "date": "2026-04-01"
    }, follow_redirects=True)
    assert b"Rice Updated" in rv.data

def test_delete_expense(client, app):
    register_and_login(client)
    client.post("/expenses/add", data={
        "crop_type": "Yam", "seed_cost": "3000", "fertilizer_cost": "1500",
        "labor_cost": "7000", "irrigation_cost": "500", "transport_cost": "800",
        "other_cost": "200", "farm_size": "1.0", "date": "2026-04-01"
    })
    with app.app_context():
        expense_id = Expense.query.first().id
    client.post(f"/expenses/delete/{expense_id}", follow_redirects=True)
    with app.app_context():
        assert db.session.get(Expense, expense_id) is None

def test_expense_total_property():
    e = Expense(
        crop_type="Maize", seed_cost=5000, fertilizer_cost=3000,
        labor_cost=10000, irrigation_cost=2000, transport_cost=1500,
        other_cost=500, farm_size=2.5, date=date.today(), user_id=1
    )
    assert e.total == 22000.0

def test_cannot_edit_other_users_expense(client, app):
    # User 1 creates expense
    register_and_login(client)
    client.post("/expenses/add", data={
        "crop_type": "Maize", "seed_cost": "5000", "fertilizer_cost": "3000",
        "labor_cost": "10000", "irrigation_cost": "2000", "transport_cost": "1500",
        "other_cost": "500", "farm_size": "2.5", "date": "2026-04-01"
    })
    with app.app_context():
        expense_id = Expense.query.first().id
    # Log out and register user 2
    client.get("/auth/logout")
    client.post("/auth/register", data={
        "name": "Farmer 2", "email": "user2@farm.com",
        "password": "Password1!", "confirm_password": "Password1!"
    })
    client.post("/auth/login", data={"email": "user2@farm.com", "password": "Password1!"})
    # User 2 tries to edit user 1's expense
    rv = client.post(f"/expenses/edit/{expense_id}", data={
        "crop_type": "Stolen", "seed_cost": "0", "fertilizer_cost": "0",
        "labor_cost": "0", "irrigation_cost": "0", "transport_cost": "0",
        "other_cost": "0", "farm_size": "1.0", "date": "2026-04-01"
    })
    assert rv.status_code == 404
