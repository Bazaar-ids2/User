
def test_get_own_profile_success(client, regular_user):
    response = client.get("/users/me", headers={"X-User-Id": str(regular_user.id)})
    assert response.status_code == 200
    body = response.json()
    assert body["id"] == regular_user.id
    assert body["email"] == regular_user.email
    assert body["name"] == regular_user.name


def test_get_own_profile_without_header(client):
    response = client.get("/users/me")
    assert response.status_code == 422


def test_get_own_profile_nonexistent_user(client):
    response = client.get("/users/me", headers={"X-User-Id": "9999"})
    assert response.status_code == 401


def test_get_public_profile_success(client, regular_user):
    response = client.get(f"/users/{regular_user.id}/profile")
    assert response.status_code == 200
    body = response.json()
    assert body["id"] == regular_user.id
    assert body["name"] == regular_user.name
    assert "email" not in body
    assert "is_admin" not in body


def test_get_public_profile_blocked_user(client, db, admin_user, regular_user):
    regular_user.is_blocked = True
    db.commit()

    response = client.get(f"/users/{regular_user.id}/profile")
    assert response.status_code == 403
    assert response.json()["detail"] == "Este perfil no está disponible."


def test_get_public_profile_nonexistent_user(client):
    response = client.get("/users/9999/profile")
    assert response.status_code == 404