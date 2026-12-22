from tests.conftest import register


def test_user_cannot_view_another_private_profile(client):
    customer = register(client, "one@example.com")
    register(client, "two@example.com")
    import re
    token_profile = client.get("/api/auth/me", headers=customer)
    assert token_profile.status_code == 200
    other_id = "00000000-0000-0000-0000-000000000000"
    response = client.get(f"/api/users/{other_id}", headers=customer)
    assert response.status_code == 403


def test_admin_required(client):
    customer = register(client)
    response = client.get("/api/admin/dashboard", headers=customer)
    assert response.status_code == 403
