import pytest
from app import create_app

@pytest.fixture
def client():
    app = create_app({"TESTING": True, "WTF_CSRF_ENABLED": False,
                      "SQLALCHEMY_DATABASE_URI": "sqlite://"})
    return app.test_client()

def signup(client, password="Passw0rdx"):
    return client.post("/signup", data={"name": "Ali", "email": "ali@test.com", "password": password})

def test_signup_goes_to_consent(client):
    assert signup(client).headers["Location"] == "/consent"

def test_weak_password_rejected(client):
    assert b"Password needs" in signup(client, "abc").data

def test_wrong_login(client):
    signup(client)
    client.post("/logout")
    r = client.post("/login", data={"email": "ali@test.com", "password": "bad"})
    assert b"Wrong email or password" in r.data

def test_dashboard_needs_login(client):
    assert "/login" in client.get("/").headers["Location"]
