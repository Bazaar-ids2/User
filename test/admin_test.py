import pytest
from pwdlib import PasswordHash
from app.models.user import User
from conftest import TestingSessionLocal

password_hash = PasswordHash.recommended()


@pytest.fixture()
def db():
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def admin_user(db):
    user = User(
        name="Admin User",
        email="admin@test.com",
        hashed_password=password_hash.hash("AdminPass1!"),
        is_admin=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture()
def regular_user(db):
    user = User(
        name="Regular User",
        email="user@test.com",
        hashed_password=password_hash.hash("UserPass1!"),
        is_admin=False,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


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
