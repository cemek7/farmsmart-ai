from app.models.income import Income
from app.models.expense import Expense
from app.extensions import db

def register_and_login(client):
    client.post("/auth/register", data={
        "name": "Farmer Ade", "email": "ade@farm.com",
        "password": "Password1!", "confirm_password": "Password1!"
    })
    client.post("/auth/login", data={"email": "ade@farm.com", "password": "Password1!"})

def test_income_list_requires_login(client):
    rv = client.get("/income/", follow_redirects=True)
    assert b"Login" in rv.data

def test_add_income_without_link(client):
    register_and_login(client)
    rv = client.post("/income/add", data={
        "crop_type": "Maize", "amount": "85000",
        "quantity": "5000", "date": "2026-05-01", "expense_id": ""
    }, follow_redirects=True)
    assert rv.status_code == 200
    assert b"Maize" in rv.data

def test_add_income_with_expense_link(client, app):
    register_and_login(client)
    client.post("/expenses/add", data={
        "crop_type": "Maize", "seed_cost": "5000", "fertilizer_cost": "3000",
        "labor_cost": "10000", "irrigation_cost": "2000", "transport_cost": "1500",
        "other_cost": "500", "farm_size": "2.5", "date": "2026-04-01"
    })
    with app.app_context():
        expense_id = Expense.query.first().id
    rv = client.post("/income/add", data={
        "crop_type": "Maize", "amount": "85000",
        "quantity": "5000", "date": "2026-05-01",
        "expense_id": str(expense_id)
    }, follow_redirects=True)
    assert rv.status_code == 200
    with app.app_context():
        income = Income.query.first()
        assert income.expense_id == expense_id
        assert income.is_paired is True

def test_income_unlinked_is_not_paired(client, app):
    register_and_login(client)
    client.post("/income/add", data={
        "crop_type": "Rice", "amount": "60000",
        "quantity": "3000", "date": "2026-05-01", "expense_id": ""
    })
    with app.app_context():
        income = Income.query.first()
        assert income.is_paired is False

def test_delete_income(client, app):
    register_and_login(client)
    client.post("/income/add", data={
        "crop_type": "Cassava", "amount": "40000",
        "quantity": "8000", "date": "2026-05-01", "expense_id": ""
    })
    with app.app_context():
        income_id = Income.query.first().id
    client.post(f"/income/delete/{income_id}", follow_redirects=True)
    with app.app_context():
        assert db.session.get(Income, income_id) is None

def test_cannot_link_other_users_expense(client, app):
    """User 2 cannot link to User 1's expense — income should save unlinked."""
    # User 1 creates expense
    client.post("/auth/register", data={
        "name": "User1", "email": "u1@farm.com",
        "password": "Password1!", "confirm_password": "Password1!"
    })
    client.post("/auth/login", data={"email": "u1@farm.com", "password": "Password1!"})
    client.post("/expenses/add", data={
        "crop_type": "Maize", "seed_cost": "5000", "fertilizer_cost": "3000",
        "labor_cost": "10000", "irrigation_cost": "2000", "transport_cost": "1500",
        "other_cost": "500", "farm_size": "2.5", "date": "2026-04-01"
    })
    with app.app_context():
        expense_id = Expense.query.first().id
    # User 2 logs in and tries to link to User 1's expense
    client.get("/auth/logout")
    client.post("/auth/register", data={
        "name": "User2", "email": "u2@farm.com",
        "password": "Password1!", "confirm_password": "Password1!"
    })
    client.post("/auth/login", data={"email": "u2@farm.com", "password": "Password1!"})
    client.post("/income/add", data={
        "crop_type": "Maize", "amount": "85000",
        "quantity": "5000", "date": "2026-05-01",
        "expense_id": str(expense_id)
    })
    with app.app_context():
        income = Income.query.order_by(Income.id.desc()).first()
        assert income.expense_id is None  # link was silently rejected
