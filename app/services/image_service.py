import cloudinary
import cloudinary.uploader
from fastapi import HTTPException, status
from app.config import CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, CLOUDINARY_API_SECRET

MAX_SIZE = 5 * 1024 * 1024  

cloudinary.config(
    cloud_name=CLOUDINARY_CLOUD_NAME,
    api_key=CLOUDINARY_API_KEY,
    api_secret=CLOUDINARY_API_SECRET
)

def upload_profile_picture(file_bytes: bytes, content_type: str, user_id: int) -> str:
    if len(file_bytes) > MAX_SIZE:
        raise HTTPException(status_code=400, detail="El archivo es demasiado grande. El tamaño máximo permitido es de 5 MB.")

    if content_type not in ["image/jpeg", "image/png", "image/webp"]:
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