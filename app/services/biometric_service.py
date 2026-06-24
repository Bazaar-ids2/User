import hashlib
import secrets
from datetime import timedelta
from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.models.device_biometric import DeviceBiometric
from app.repositories.device_biometric_repository import (
    get_device_biometric_by_token_hash,
    save_device_biometric,
)
from app.repositories.user_repository import get_user_by_id
from app.services.auth_service import create_access_token, _generate_refresh_token
from app.config import ACCESS_TOKEN_EXPIRE_MINUTES


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def setup_biometric(db: Session, user_id: int) -> dict:
    raw_token = secrets.token_urlsafe(32)
    token_hash = _hash_token(raw_token)

    record = DeviceBiometric(
        user_id=user_id,
        device_token_hash=token_hash,
    )
    save_device_biometric(db, record)
    db.commit()

    return {"device_token": raw_token, "message": "Biometría configurada correctamente."}


def login_with_biometric(db: Session, device_token: str) -> dict:
    token_hash = _hash_token(device_token)
    record = get_device_biometric_by_token_hash(db, token_hash)

    if not record:
        raise HTTPException(status_code=401, detail="Dispositivo no registrado.")

    user = get_user_by_id(db, record.user_id)
    if not user:
        raise HTTPException(status_code=401, detail="Usuario no disponible.")

    if user.is_blocked:
        raise HTTPException(status_code=403, detail="Account suspended")

    access_token = create_access_token(
        data={"sub": str(user.id), "email": user.email},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    refresh_token = _generate_refresh_token(db, user.id)
    db.commit()

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }
