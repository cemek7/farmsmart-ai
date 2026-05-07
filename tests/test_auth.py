from app.models.user import User

def test_app_exists(app):
    assert app is not None

def test_app_is_testing(app):
    assert app.config["TESTING"] is True

def test_user_password_hashing():
    u = User(name="Ada", email="ada@test.com")
    u.set_password("secret123")
    assert u.check_password("secret123") is True
    assert u.check_password("wrong") is False

def test_user_password_not_stored_plain():
    u = User(name="Ada", email="ada@test.com")
    u.set_password("secret123")
    assert u.password_hash != "secret123"

def register(client, name, email, password):
    return client.post("/auth/register", data={
        "name": name, "email": email,
        "password": password, "confirm_password": password
    }, follow_redirects=True)

def login(client, email, password):
    return client.post("/auth/login", data={
        "email": email, "password": password
    }, follow_redirects=True)

def test_register_new_user(client):
    rv = register(client, "Ada Farmer", "ada@farm.com", "Password1!")
    assert rv.status_code == 200

def test_register_duplicate_email(client):
    register(client, "Ada", "ada@farm.com", "Password1!")
    rv = register(client, "Ada2", "ada@farm.com", "Password1!")
    assert b"already registered" in rv.data.lower()

def test_login_valid(client):
    register(client, "Ada", "ada@farm.com", "Password1!")
    rv = login(client, "ada@farm.com", "Password1!")
    assert rv.status_code == 200

def test_login_invalid_password(client):
    register(client, "Ada", "ada@farm.com", "Password1!")
    rv = login(client, "ada@farm.com", "wrongpass")
    assert b"invalid" in rv.data.lower()

def test_logout(client):
    register(client, "Ada", "ada@farm.com", "Password1!")
    login(client, "ada@farm.com", "Password1!")
    rv = client.get("/auth/logout", follow_redirects=True)
    assert rv.status_code == 200
