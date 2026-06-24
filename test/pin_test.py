import jwt
import pytest
from datetime import datetime, timedelta, UTC
from app.models.device_pin import DevicePin
from app.limiter import limiter
from conftest import TestingSessionLocal

VALID_PASSWORD = "PasswordDeTest1!"
USER_EMAIL = "pin@test.com"
VALID_PIN = "123456"


@pytest.fixture()
def pin_user(client):
    client.post("/users", json={"name": "Pin User", "email": USER_EMAIL, "password": VALID_PASSWORD})
    response = client.post("/auth/login", json={"email": USER_EMAIL, "password": VALID_PASSWORD})
    token = response.json()["access_token"]
    payload = jwt.decode(token, options={"verify_signature": False})
    return int(payload["sub"])


@pytest.fixture()
def pin_configured(client, pin_user):
    response = client.post(
        "/auth/pin/setup",
        json={"pin": VALID_PIN},
        headers={"X-User-Id": str(pin_user)},
    )
    return response.json()["device_token"]


# --- CA 1: Configuración del PIN ---

def test_setup_pin_success(client, pin_user):
    response = client.post(
        "/auth/pin/setup",
        json={"pin": VALID_PIN},
        headers={"X-User-Id": str(pin_user)},
    )
    assert response.status_code == 200
    body = response.json()
    assert "device_token" in body
    assert "PIN configurado" in body["message"]


def test_setup_pin_too_short(client, pin_user):
    response = client.post(
        "/auth/pin/setup",
        json={"pin": "123"},
        headers={"X-User-Id": str(pin_user)},
    )
    assert response.status_code == 422


def test_setup_pin_non_numeric(client, pin_user):
    response = client.post(
        "/auth/pin/setup",
        json={"pin": "abc123"},
        headers={"X-User-Id": str(pin_user)},
    )
    assert response.status_code == 422


def test_setup_pin_requires_auth(client):
    response = client.post("/auth/pin/setup", json={"pin": VALID_PIN})
    assert response.status_code == 422


def test_setup_returns_different_tokens_each_time(client, pin_user):
    r1 = client.post("/auth/pin/setup", json={"pin": VALID_PIN}, headers={"X-User-Id": str(pin_user)})
    r2 = client.post("/auth/pin/setup", json={"pin": VALID_PIN}, headers={"X-User-Id": str(pin_user)})
    assert r1.json()["device_token"] != r2.json()["device_token"]


# --- CA 2: Autenticación con PIN ---

def test_pin_login_success(client, pin_configured):
    response = client.post("/auth/pin/login", json={"device_token": pin_configured, "pin": VALID_PIN})
    assert response.status_code == 200
    body = response.json()
    assert "access_token" in body
    assert "refresh_token" in body


def test_pin_login_wrong_pin(client, pin_configured):
    response = client.post("/auth/pin/login", json={"device_token": pin_configured, "pin": "000000"})
    assert response.status_code == 401


def test_pin_login_unknown_token(client):
    response = client.post("/auth/pin/login", json={"device_token": "token_inventado", "pin": VALID_PIN})
    assert response.status_code == 401


# --- CA 3: Bloqueo por intentos fallidos ---

def test_pin_locked_after_max_attempts(client, pin_configured):
    for _ in range(5):
        client.post("/auth/pin/login", json={"device_token": pin_configured, "pin": "000000"})

    response = client.post("/auth/pin/login", json={"device_token": pin_configured, "pin": VALID_PIN})
    assert response.status_code == 429


def test_pin_unlocks_after_lockout_expires(client, pin_configured):
    for _ in range(5):
        client.post("/auth/pin/login", json={"device_token": pin_configured, "pin": "000000"})

    db = TestingSessionLocal()
    try:
        record = db.query(DevicePin).first()
        record.locked_until = datetime.now(UTC) - timedelta(minutes=1)
        db.commit()
    finally:
        db.close()

    limiter._storage.reset()

    response = client.post("/auth/pin/login", json={"device_token": pin_configured, "pin": VALID_PIN})
    assert response.status_code == 200


# --- CA 4: PIN ligado al dispositivo ---

def test_pin_not_valid_with_wrong_token(client, pin_configured):
    response = client.post("/auth/pin/login", json={"device_token": "otro_token_cualquiera", "pin": VALID_PIN})
    assert response.status_code == 401


def test_each_setup_generates_independent_token(client, pin_user):
    r1 = client.post("/auth/pin/setup", json={"pin": "111111"}, headers={"X-User-Id": str(pin_user)})
    r2 = client.post("/auth/pin/setup", json={"pin": "222222"}, headers={"X-User-Id": str(pin_user)})

    token1 = r1.json()["device_token"]
    token2 = r2.json()["device_token"]

    assert client.post("/auth/pin/login", json={"device_token": token1, "pin": "111111"}).status_code == 200
    assert client.post("/auth/pin/login", json={"device_token": token2, "pin": "222222"}).status_code == 200
    assert client.post("/auth/pin/login", json={"device_token": token1, "pin": "222222"}).status_code == 401


def test_pin_login_blocked_user(client, pin_configured, pin_user, db):
    from app.models.user import User
    user = db.query(User).filter(User.id == pin_user).first()
    user.is_blocked = True
    db.commit()

    # Test with correct PIN
    response_correct = client.post(
        "/auth/pin/login",
        json={"device_token": pin_configured, "pin": VALID_PIN},
    )
    assert response_correct.status_code == 403
    assert response_correct.json()["detail"] == "Account suspended"

    # Test with wrong PIN
    response_wrong = client.post(
        "/auth/pin/login",
        json={"device_token": pin_configured, "pin": "999999"},
    )
    assert response_wrong.status_code == 403
    assert response_wrong.json()["detail"] == "Account suspended"
