from tests.conftest import register


def test_register_login_and_profile(client):
    headers = register(client)
    profile = client.get("/api/auth/me", headers=headers)
    assert profile.status_code == 200
    assert profile.json()["email"] == "customer@example.com"


def test_duplicate_registration(client):
    register(client)
    response = client.post("/api/auth/register", json={
        "email": "customer@example.com",
        "password": "StrongPass123",
        "full_name": "Another User",
        "role": "CUSTOMER",
    })
    assert response.status_code == 409


def test_incorrect_password_and_invalid_token(client):
    register(client)
    login = client.post("/api/auth/login", json={
        "email": "customer@example.com",
        "password": "WrongPass123",
    })
    assert login.status_code == 401
    assert client.get("/api/auth/me", headers={"Authorization": "Bearer invalid"}).status_code == 401
