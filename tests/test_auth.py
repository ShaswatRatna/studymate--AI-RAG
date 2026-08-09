def test_register_creates_user_and_returns_token(client):
    response = client.post(
        "/api/auth/register",
        json={"name": "Aizen", "email": "aizen@example.com", "password": "SuperSecret123"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["data"]["user"]["email"] == "aizen@example.com"
    assert body["data"]["access_token"]


def test_register_duplicate_email_returns_conflict(client):
    payload = {"name": "Aizen", "email": "dup@example.com", "password": "SuperSecret123"}
    client.post("/api/auth/register", json=payload)
    response = client.post("/api/auth/register", json=payload)
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "CONFLICT"


def test_login_with_correct_credentials_succeeds(client):
    client.post(
        "/api/auth/register",
        json={"name": "Aizen", "email": "login@example.com", "password": "SuperSecret123"},
    )
    response = client.post(
        "/api/auth/login", json={"email": "login@example.com", "password": "SuperSecret123"}
    )
    assert response.status_code == 200
    assert response.json()["data"]["access_token"]


def test_login_with_wrong_password_returns_unauthorized(client):
    client.post(
        "/api/auth/register",
        json={"name": "Aizen", "email": "wrongpw@example.com", "password": "SuperSecret123"},
    )
    response = client.post(
        "/api/auth/login", json={"email": "wrongpw@example.com", "password": "WrongPassword"}
    )
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "UNAUTHORIZED"


def test_me_requires_valid_token(client):
    response = client.get("/api/auth/me")
    assert response.status_code == 401


def test_me_returns_current_user_with_valid_token(client, registered_user):
    headers, user_id = registered_user
    response = client.get("/api/auth/me", headers=headers)
    assert response.status_code == 200
    assert response.json()["data"]["id"] == user_id
