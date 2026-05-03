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
