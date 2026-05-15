from unittest.mock import patch
import io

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


def test_update_profile_name(client, regular_user):
    response = client.patch(
        "/users/me",
        json={"name": "Nuevo Nombre"},
        headers={"X-User-Id": str(regular_user.id)}
    )
    assert response.status_code == 200
    assert response.json()["name"] == "Nuevo Nombre"


def test_update_profile_description(client, regular_user):
    response = client.patch(
        "/users/me",
        json={"description": "Nueva descripción"},
        headers={"X-User-Id": str(regular_user.id)}
    )
    assert response.status_code == 200
    assert response.json()["description"] == "Nueva descripción"


def test_update_profile_description_too_long(client, regular_user):
    response = client.patch(
        "/users/me",
        json={"description": "a" * 501},
        headers={"X-User-Id": str(regular_user.id)}
    )
    assert response.status_code == 422


def test_update_profile_without_header(client):
    response = client.patch("/users/me", json={"name": "Nuevo Nombre"})
    assert response.status_code == 422


def test_update_profile_name_too_short(client, regular_user):
    response = client.patch(
        "/users/me",
        json={"name": "ab"},
        headers={"X-User-Id": str(regular_user.id)}
    )
    assert response.status_code == 422


JPEG_MAGIC = b"\xff\xd8\xff" + b"\x00" * 10
PNG_MAGIC = b"\x89PNG\r\n\x1a\n" + b"\x00" * 10
WEBP_MAGIC = b"RIFF\x00\x00\x00\x00WEBP" + b"\x00" * 10


def test_update_profile_picture_success(client, regular_user):
    with patch("app.services.image_service.cloudinary.uploader.upload") as mock_upload:
        mock_upload.return_value = {"secure_url": "https://cloudinary.com/test.jpg"}

        response = client.patch(
            "/users/me/profile-picture",
            files={"file": ("test.jpg", io.BytesIO(JPEG_MAGIC), "image/jpeg")},
            headers={"X-User-Id": str(regular_user.id)}
        )
        assert response.status_code == 200
        assert response.json()["profile_picture_url"] == "https://cloudinary.com/test.jpg"


def test_update_profile_picture_png_success(client, regular_user):
    with patch("app.services.image_service.cloudinary.uploader.upload") as mock_upload:
        mock_upload.return_value = {"secure_url": "https://cloudinary.com/test.png"}

        response = client.patch(
            "/users/me/profile-picture",
            files={"file": ("test.png", io.BytesIO(PNG_MAGIC), "image/png")},
            headers={"X-User-Id": str(regular_user.id)}
        )
        assert response.status_code == 200


def test_update_profile_picture_webp_success(client, regular_user):
    with patch("app.services.image_service.cloudinary.uploader.upload") as mock_upload:
        mock_upload.return_value = {"secure_url": "https://cloudinary.com/test.webp"}

        response = client.patch(
            "/users/me/profile-picture",
            files={"file": ("test.webp", io.BytesIO(WEBP_MAGIC), "image/webp")},
            headers={"X-User-Id": str(regular_user.id)}
        )
        assert response.status_code == 200


def test_update_profile_picture_invalid_type(client, regular_user):
    fake_file = io.BytesIO(b"fake content without magic bytes")
    response = client.patch(
        "/users/me/profile-picture",
        files={"file": ("test.pdf", fake_file, "application/pdf")},
        headers={"X-User-Id": str(regular_user.id)}
    )
    assert response.status_code == 400


def test_update_profile_picture_fake_content_type(client, regular_user):
    # archivo no-imagen con content_type "image/jpeg" — debe rechazarse por magic bytes
    fake_file = io.BytesIO(b"PK\x03\x04" + b"\x00" * 10)  # magic bytes de ZIP
    response = client.patch(
        "/users/me/profile-picture",
        files={"file": ("malicious.jpg", fake_file, "image/jpeg")},
        headers={"X-User-Id": str(regular_user.id)}
    )
    assert response.status_code == 400


def test_update_profile_picture_without_header(client):
    fake_image = io.BytesIO(b"fake image content")
    response = client.patch(
        "/users/me/profile-picture",
        files={"file": ("test.jpg", fake_image, "image/jpeg")}
    )
    assert response.status_code == 422