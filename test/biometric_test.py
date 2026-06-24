import jwt
import pytest
from conftest import TestingSessionLocal

VALID_PASSWORD = "PasswordDeTest1!"
USER_EMAIL = "biometric@test.com"


@pytest.fixture()
def biometric_user(client):
    client.post("/users", json={"name": "Biometric User", "email": USER_EMAIL, "password": VALID_PASSWORD})
    response = client.post("/auth/login", json={"email": USER_EMAIL, "password": VALID_PASSWORD})
    token = response.json()["access_token"]
    payload = jwt.decode(token, options={"verify_signature": False})
    return int(payload["sub"])


@pytest.fixture()
def biometric_configured(client, biometric_user):
    response = client.post(
        "/auth/biometric/setup",
        headers={"X-User-Id": str(biometric_user)},
    )
    return response.json()["device_token"]


def test_biometric_setup_success(client, biometric_user):
    response = client.post(
        "/auth/biometric/setup",
        headers={"X-User-Id": str(biometric_user)},
    )
    assert response.status_code == 200
    body = response.json()
    assert "device_token" in body
    assert "message" in body


def test_biometric_setup_requires_auth(client):
    response = client.post("/auth/biometric/setup")
    assert response.status_code == 422


def test_biometric_setup_returns_different_tokens_each_time(client, biometric_user):
    r1 = client.post("/auth/biometric/setup", headers={"X-User-Id": str(biometric_user)})
    r2 = client.post("/auth/biometric/setup", headers={"X-User-Id": str(biometric_user)})
    assert r1.json()["device_token"] != r2.json()["device_token"]


def test_biometric_login_success(client, biometric_configured):
    response = client.post(
        "/auth/biometric/login",
        json={"device_token": biometric_configured},
    )
    assert response.status_code == 200
    body = response.json()
    assert "access_token" in body
    assert "refresh_token" in body
    assert body["token_type"] == "bearer"


def test_biometric_login_returns_jwt_with_correct_user(client, biometric_configured, biometric_user):
    response = client.post(
        "/auth/biometric/login",
        json={"device_token": biometric_configured},
    )
    payload = jwt.decode(response.json()["access_token"], options={"verify_signature": False})
    assert int(payload["sub"]) == biometric_user


def test_biometric_login_unknown_token(client):
    response = client.post(
        "/auth/biometric/login",
        json={"device_token": "token_inventado"},
    )
    assert response.status_code == 401


def test_biometric_login_blocked_user(client, biometric_configured, biometric_user, db):
    from app.models.user import User
    user = db.query(User).filter(User.id == biometric_user).first()
    user.is_blocked = True
    db.commit()

    response = client.post(
        "/auth/biometric/login",
        json={"device_token": biometric_configured},
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "Account suspended"


def test_each_setup_generates_independent_token(client, biometric_user):
    r1 = client.post("/auth/biometric/setup", headers={"X-User-Id": str(biometric_user)})
    r2 = client.post("/auth/biometric/setup", headers={"X-User-Id": str(biometric_user)})

    token1 = r1.json()["device_token"]
    token2 = r2.json()["device_token"]

    assert client.post("/auth/biometric/login", json={"device_token": token1}).status_code == 200
    assert client.post("/auth/biometric/login", json={"device_token": token2}).status_code == 200
