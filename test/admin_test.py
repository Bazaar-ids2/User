import pytest
import httpx
from unittest.mock import patch, MagicMock
from app.models.user import User

# --- GET /admin/users ---

def test_admin_can_list_users(client, admin_user, regular_user):
    response = client.get("/admin/users", headers={"X-User-Id": str(admin_user.id)})
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_regular_user_cannot_list_users(client, admin_user, regular_user):
    response = client.get("/admin/users", headers={"X-User-Id": str(regular_user.id)})
    assert response.status_code == 403


def test_list_users_without_header(client):
    response = client.get("/admin/users")
    assert response.status_code == 422


def test_list_users_with_nonexistent_user_id(client):
    response = client.get("/admin/users", headers={"X-User-Id": "9999"})
    assert response.status_code == 403


# --- PATCH /admin/users/{id}/promote ---

def test_admin_can_promote_user(client, admin_user, regular_user):
    response = client.patch(
        f"/admin/users/{regular_user.id}/promote",
        headers={"X-User-Id": str(admin_user.id)},
    )
    assert response.status_code == 200
    assert response.json()["is_admin"] is True


def test_regular_user_cannot_promote(client, admin_user, regular_user):
    response = client.patch(
        f"/admin/users/{admin_user.id}/promote",
        headers={"X-User-Id": str(regular_user.id)},
    )
    assert response.status_code == 403


def test_promote_nonexistent_user(client, admin_user):
    response = client.patch(
        "/admin/users/9999/promote",
        headers={"X-User-Id": str(admin_user.id)},
    )
    assert response.status_code == 404


def test_promote_already_admin_is_idempotent(client, admin_user):
    response = client.patch(
        f"/admin/users/{admin_user.id}/promote",
        headers={"X-User-Id": str(admin_user.id)},
    )
    assert response.status_code == 200
    assert response.json()["is_admin"] is True


def test_promote_without_header(client, regular_user):
    response = client.patch(f"/admin/users/{regular_user.id}/promote")
    assert response.status_code == 422


# --- PATCH /admin/users/{id}/demote ---

def test_admin_can_demote_user(client, admin_user, regular_user):
    client.patch(
        f"/admin/users/{regular_user.id}/promote",
        headers={"X-User-Id": str(admin_user.id)},
    )
    response = client.patch(
        f"/admin/users/{regular_user.id}/demote",
        headers={"X-User-Id": str(admin_user.id)},
    )
    assert response.status_code == 200
    assert response.json()["is_admin"] is False


def test_regular_user_cannot_demote(client, admin_user, regular_user):
    response = client.patch(
        f"/admin/users/{admin_user.id}/demote",
        headers={"X-User-Id": str(regular_user.id)},
    )
    assert response.status_code == 403


def test_demote_nonexistent_user(client, admin_user):
    response = client.patch(
        "/admin/users/9999/demote",
        headers={"X-User-Id": str(admin_user.id)},
    )
    assert response.status_code == 404


def test_demote_already_regular_user_is_idempotent(client, admin_user, regular_user):
    response = client.patch(
        f"/admin/users/{regular_user.id}/demote",
        headers={"X-User-Id": str(admin_user.id)},
    )
    assert response.status_code == 200
    assert response.json()["is_admin"] is False


def test_demote_without_header(client, admin_user):
    response = client.patch(f"/admin/users/{admin_user.id}/demote")
    assert response.status_code == 422


# --- PATCH /admin/users/{id}/block ---

def test_admin_can_block_user(client, admin_user, regular_user):
    with patch("app.services.products_service.httpx.patch") as mock_patch:
        mock_patch.return_value = MagicMock(raise_for_status=lambda: None)
        response = client.patch(
            f"/admin/users/{regular_user.id}/block",
            headers={"X-User-Id": str(admin_user.id)},
        )
    assert response.status_code == 200
    assert response.json()["is_blocked"] is True


def test_admin_cannot_block_themselves(client, admin_user):
    response = client.patch(
        f"/admin/users/{admin_user.id}/block",
        headers={"X-User-Id": str(admin_user.id)},
    )
    assert response.status_code == 400


def test_block_nonexistent_user(client, admin_user):
    with patch("app.services.products_service.httpx.patch"):
        response = client.patch(
            "/admin/users/9999/block",
            headers={"X-User-Id": str(admin_user.id)},
        )
    assert response.status_code == 404


def test_block_products_service_http_error(client, admin_user, regular_user):
    with patch("app.services.products_service.httpx.patch") as mock_patch:
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_patch.return_value.raise_for_status.side_effect = httpx.HTTPStatusError(
            message="error", request=MagicMock(), response=mock_response
        )
        response = client.patch(
            f"/admin/users/{regular_user.id}/block",
            headers={"X-User-Id": str(admin_user.id)},
        )
    assert response.status_code == 502


def test_block_products_service_unavailable(client, admin_user, regular_user):
    with patch("app.services.products_service.httpx.patch") as mock_patch:
        mock_patch.side_effect = httpx.RequestError("connection refused")
        response = client.patch(
            f"/admin/users/{regular_user.id}/block",
            headers={"X-User-Id": str(admin_user.id)},
        )
    assert response.status_code == 502


# --- PATCH /admin/users/{id}/unblock ---

def test_admin_can_unblock_user(client, admin_user, regular_user, db):
    regular_user.is_blocked = True
    db.commit()

    with patch("app.services.products_service.httpx.patch") as mock_patch:
        mock_patch.return_value = MagicMock(raise_for_status=lambda: None)
        response = client.patch(
            f"/admin/users/{regular_user.id}/unblock",
            headers={"X-User-Id": str(admin_user.id)},
        )
    assert response.status_code == 200
    assert response.json()["is_blocked"] is False


def test_unblock_nonexistent_user(client, admin_user):
    response = client.patch(
        "/admin/users/9999/unblock",
        headers={"X-User-Id": str(admin_user.id)},
    )
    assert response.status_code == 404


def test_unblock_products_service_http_error(client, admin_user, regular_user, db):
    regular_user.is_blocked = True
    db.commit()

    with patch("app.services.products_service.httpx.patch") as mock_patch:
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_patch.return_value.raise_for_status.side_effect = httpx.HTTPStatusError(
            message="error", request=MagicMock(), response=mock_response
        )
        response = client.patch(
            f"/admin/users/{regular_user.id}/unblock",
            headers={"X-User-Id": str(admin_user.id)},
        )
    assert response.status_code == 502


def test_unblock_products_service_unavailable(client, admin_user, regular_user, db):
    regular_user.is_blocked = True
    db.commit()

    with patch("app.services.products_service.httpx.patch") as mock_patch:
        mock_patch.side_effect = httpx.RequestError("connection refused")
        response = client.patch(
            f"/admin/users/{regular_user.id}/unblock",
            headers={"X-User-Id": str(admin_user.id)},
        )
    assert response.status_code == 502
