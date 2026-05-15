import cloudinary
import cloudinary.uploader
from fastapi import HTTPException, status
from app.config import CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, CLOUDINARY_API_SECRET, MAX_PROFILE_PICTURE_SIZE

cloudinary.config(
    cloud_name=CLOUDINARY_CLOUD_NAME,
    api_key=CLOUDINARY_API_KEY,
    api_secret=CLOUDINARY_API_SECRET
)

MAGIC_BYTES = {
    b"\xff\xd8\xff": "image/jpeg",
    b"\x89PNG\r\n\x1a\n": "image/png",
}

def _is_valid_image(file_bytes: bytes) -> bool:
    for signature in MAGIC_BYTES:
        if file_bytes.startswith(signature):
            return True
    # WebP: "RIFF" en bytes 0-3 y "WEBP" en bytes 8-11
    if file_bytes[:4] == b"RIFF" and file_bytes[8:12] == b"WEBP":
        return True
    return False


def upload_profile_picture(file_bytes: bytes, content_type: str, user_id: int) -> str:
    if len(file_bytes) > MAX_PROFILE_PICTURE_SIZE:
        raise HTTPException(status_code=400, detail="El archivo es demasiado grande. El tamaño máximo permitido es de 5 MB.")

    if not _is_valid_image(file_bytes):
        raise HTTPException(status_code=400, detail="Tipo de archivo inválido")
    
    try:
        result = cloudinary.uploader.upload(
            file_bytes,
            folder="users/profile_pictures",
            public_id=f"user_{user_id}",
            overwrite=True,
        )
        return result["secure_url"]
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Error al subir imagen: {str(e)}")