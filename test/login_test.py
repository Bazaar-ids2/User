def create_test_user(client):
    payload = {
        "name": "Rodrigo",
        "email": "rodrigo@test.com",
        "password": "PasswordDeTest1!"
    }
    return client.post("/users", json=payload)


def test_login_success(client):
    create_test_user(client)

    payload = {
        "email": "rodrigo@test.com",
        "password": "PasswordDeTest1!"
    }

    response = client.post("/auth/login", json=payload)

    assert response.status_code == 200

    body = response.json()

    assert "access_token" in body
    assert "refresh_token" in body
    assert "token_type" in body
    assert isinstance(body["access_token"], str)
    assert isinstance(body["refresh_token"], str)
    assert len(body["access_token"]) > 0
    assert len(body["refresh_token"]) > 0
    assert body["token_type"] == "bearer"


def test_login_wrong_password(client):
    create_test_user(client)

    payload = {
        "email": "rodrigo@test.com",
        "password": "PasswordIncorrecta1!"
    }

    response = client.post("/auth/login", json=payload)

    assert response.status_code == 401

    body = response.json()
    assert body["detail"] == "Invalid Credentials"


def test_login_nonexistent_email(client):
    payload = {
        "email": "noexiste@test.com",
        "password": "PasswordDeTest1!"
    }

    response = client.post("/auth/login", json=payload)

    assert response.status_code == 401

    body = response.json()
    assert body["detail"] == "Invalid Credentials"


def test_login_invalid_email_format(client):
    payload = {
        "email": "esto-no-es-un-mail",
        "password": "PasswordDeTest1!"
    }

    response = client.post("/auth/login", json=payload)

    assert response.status_code == 422


def test_login_email_as_int(client):
    payload = {
        "email": 12345,
        "password": "PasswordDeTest1!"
    }

    response = client.post("/auth/login", json=payload)

    assert response.status_code == 422


def test_login_email_as_boolean(client):
    payload = {
        "email": True,
        "password": "PasswordDeTest1!"
    }

    response = client.post("/auth/login", json=payload)

    assert response.status_code == 422


def test_login_password_as_int(client):
    payload = {
        "email": "rodrigo@test.com",
        "password": 12345
    }

    response = client.post("/auth/login", json=payload)

    assert response.status_code == 422


def test_login_password_as_boolean(client):
    payload = {
        "email": "rodrigo@test.com",
        "password": False
    }

    response = client.post("/auth/login", json=payload)

    assert response.status_code == 422


def test_login_empty_email(client):
    payload = {
        "email": "",
        "password": "PasswordDeTest1!"
    }

    response = client.post("/auth/login", json=payload)

    assert response.status_code == 422


def test_login_empty_password(client):
    payload = {
        "email": "rodrigo@test.com",
        "password": ""
    }

    response = client.post("/auth/login", json=payload)

    assert response.status_code == 422


def test_login_missing_email(client):
    payload = {
        "password": "PasswordDeTest1!"
    }

    response = client.post("/auth/login", json=payload)

    assert response.status_code == 422


def test_login_missing_password(client):
    payload = {
        "email": "rodrigo@test.com"
    }

    response = client.post("/auth/login", json=payload)

    assert response.status_code == 422


def test_login_empty_body(client):
    response = client.post("/auth/login", json={})

    assert response.status_code == 422


def test_login_null_email(client):
    payload = {
        "email": None,
        "password": "PasswordDeTest1!"
    }

    response = client.post("/auth/login", json=payload)

    assert response.status_code == 422


def test_login_null_password(client):
    payload = {
        "email": "rodrigo@test.com",
        "password": None
    }

    response = client.post("/auth/login", json=payload)

    assert response.status_code == 422


def test_login_blocked_user(client, db):
    from app.models.user import User
    create_test_user(client)

    # Block the user
    user = db.query(User).filter(User.email == "rodrigo@test.com").first()
    user.is_blocked = True
    db.commit()

    # Test with correct password
    payload_correct = {
        "email": "rodrigo@test.com",
        "password": "PasswordDeTest1!"
    }
    response_correct = client.post("/auth/login", json=payload_correct)
    assert response_correct.status_code == 403
    assert response_correct.json()["detail"] == "Account suspended"

    # Test with wrong password (should also be directly rejected with 403)
    payload_wrong = {
        "email": "rodrigo@test.com",
        "password": "PasswordIncorrecta1!"
    }
    response_wrong = client.post("/auth/login", json=payload_wrong)
    assert response_wrong.status_code == 403
    assert response_wrong.json()["detail"] == "Account suspended"