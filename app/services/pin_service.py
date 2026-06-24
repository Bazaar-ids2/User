import hashlib
import secrets
from datetime import datetime, timedelta, UTC
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from pwdlib import PasswordHash

from app.config import PIN_MAX_ATTEMPTS, PIN_LOCKOUT_MINUTES, ACCESS_TOKEN_EXPIRE_MINUTES
from app.models.device_pin import DevicePin
from app.repositories.device_pin_repository import get_device_pin_by_token_hash, save_device_pin
from app.repositories.user_repository import get_user_by_id
from app.services.auth_service import create_access_token, _generate_refresh_token

password_hash = PasswordHash.recommended()
#test_comment

def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def setup_pin(db: Session, user_id: int, pin: str) -> dict:
    raw_token = secrets.token_urlsafe(32)
    token_hash = _hash_token(raw_token)

    record = DevicePin(
        user_id=user_id,
        device_token_hash=token_hash,
        pin_hash=password_hash.hash(pin),
    )
    save_device_pin(db, record)
    db.commit()

    return {"device_token": raw_token, "message": "PIN configurado correctamente."}


def login_with_pin(db: Session, device_token: str, pin: str) -> dict:
    token_hash = _hash_token(device_token)
    record = get_device_pin_by_token_hash(db, token_hash)

    if not record:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Dispositivo no registrado.",
        )

    user = get_user_by_id(db, record.user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario no disponible.",
        )

    if user.is_blocked:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account suspended",
        )

    now = datetime.now(UTC)
    if record.locked_until and record.locked_until > now:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Acceso por PIN bloqueado temporalmente. Intentá con email y contraseña.",
        )

    if not password_hash.verify(pin, record.pin_hash):
        record.failed_attempts += 1
        if record.failed_attempts >= PIN_MAX_ATTEMPTS:
            record.locked_until = now + timedelta(minutes=PIN_LOCKOUT_MINUTES)
            record.failed_attempts = 0
            db.commit()
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Acceso por PIN bloqueado temporalmente. Intentá con email y contraseña.",
            )
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="PIN incorrecto.",
        )

    record.failed_attempts = 0
    record.locked_until = None

    access_token = create_access_token(
        data={"sub": str(user.id), "email": user.email},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    refresh_token = _generate_refresh_token(db, user.id)
    db.commit()

    return {"access_token": access_token, "refresh_token": refresh_token, "token_type": "bearer"}  # nosec B105
