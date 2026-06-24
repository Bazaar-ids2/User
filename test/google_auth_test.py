from unittest.mock import MagicMock, patch
from app.models.user import User


GOOGLE_USER_INFO = {
    "sub": "google-id-123",
    "email": "rodrigo@test.com",
    "name": "Rodrigo Test",
}


def _mock_httpx_client(token_status=200, userinfo_status=200, user_info=None):
    if user_info is None:
        user_info = GOOGLE_USER_INFO

    token_response = MagicMock()
    token_response.status_code = token_status
    token_response.json.return_value = {"access_token": "google-access-token"}

    userinfo_response = MagicMock()
    userinfo_response.status_code = userinfo_status
    userinfo_response.json.return_value = user_info

    mock_client = MagicMock()
    mock_client.__enter__ = MagicMock(return_value=mock_client)
    mock_client.__exit__ = MagicMock(return_value=False)
    mock_client.post.return_value = token_response
    mock_client.get.return_value = userinfo_response

    return mock_client


def test_google_auth_url(client):
    response = client.get("/auth/google")

    assert response.status_code == 200
    body = response.json()
    assert "url" in body
    assert "accounts.google.com" in body["url"]
    assert "openid" in body["url"]


def test_google_callback_new_user(client):
    mock_client = _mock_httpx_client()

    with patch("httpx.Client", return_value=mock_client):
        response = client.get("/auth/google/callback?code=valid-code", follow_redirects=False)

    assert response.status_code == 307
    location = response.headers["location"]
    assert location.startswith("bazaar://auth?token=")
    assert len(location) > len("bazaar://auth?token=")


def test_google_callback_existing_user_without_google_id(client):
    client.post("/users", json={
        "name": "Rodrigo Test",
        "email": "rodrigo@test.com",
        "password": "PasswordDeTest1!"
    })

    mock_client = _mock_httpx_client()

    with patch("httpx.Client", return_value=mock_client):
        response = client.get("/auth/google/callback?code=valid-code", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"].startswith("bazaar://auth?token=")


def test_google_callback_existing_user_with_google_id(client):
    mock_client = _mock_httpx_client()

    with patch("httpx.Client", return_value=mock_client):
        client.get("/auth/google/callback?code=valid-code", follow_redirects=False)
        response = client.get("/auth/google/callback?code=valid-code", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"].startswith("bazaar://auth?token=")


def test_google_callback_token_exchange_fails(client):
    mock_client = _mock_httpx_client(token_status=400)

    with patch("httpx.Client", return_value=mock_client):
        response = client.get("/auth/google/callback?code=invalid-code")

    assert response.status_code == 503


def test_google_callback_userinfo_fails(client):
    mock_client = _mock_httpx_client(userinfo_status=401)

    with patch("httpx.Client", return_value=mock_client):
        response = client.get("/auth/google/callback?code=valid-code")

    assert response.status_code == 503


def test_google_callback_network_error_on_token(client):
    import httpx

    mock_client = MagicMock()
    mock_client.__enter__ = MagicMock(return_value=mock_client)
    mock_client.__exit__ = MagicMock(return_value=False)
    mock_client.post.side_effect = httpx.RequestError("connection error")

    with patch("httpx.Client", return_value=mock_client):
        response = client.get("/auth/google/callback?code=valid-code")

    assert response.status_code == 503


def test_google_callback_network_error_on_userinfo(client):
    import httpx

    token_response = MagicMock()
    token_response.status_code = 200
    token_response.json.return_value = {"access_token": "google-access-token"}

    call_count = 0

    def client_factory(*args, **kwargs):
        nonlocal call_count
        call_count += 1
        mock = MagicMock()
        mock.__enter__ = MagicMock(return_value=mock)
        mock.__exit__ = MagicMock(return_value=False)
        if call_count == 1:
            mock.post.return_value = token_response
        else:
            mock.get.side_effect = httpx.RequestError("connection error")
        return mock

    with patch("httpx.Client", side_effect=client_factory):
        response = client.get("/auth/google/callback?code=valid-code")

    assert response.status_code == 503


def test_google_callback_missing_code(client):
    response = client.get("/auth/google/callback")

    assert response.status_code == 422


def test_google_callback_blocked_user(client, db):
    from app.models.user import User
    client.post("/users", json={
        "name": "Rodrigo Test",
        "email": "rodrigo@test.com",
        "password": "PasswordDeTest1!"
    })
    user = db.query(User).filter(User.email == "rodrigo@test.com").first()
    user.is_blocked = True
    db.commit()

    mock_client = _mock_httpx_client()

    with patch("httpx.Client", return_value=mock_client):
        response = client.get("/auth/google/callback?code=valid-code", follow_redirects=False)

    assert response.status_code == 403
    assert response.json()["detail"] == "Account suspended"
