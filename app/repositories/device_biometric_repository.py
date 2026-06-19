from sqlalchemy.orm import Session
from app.models.device_biometric import DeviceBiometric


def get_device_biometric_by_token_hash(db: Session, token_hash: str) -> DeviceBiometric | None:
    return db.query(DeviceBiometric).filter(DeviceBiometric.device_token_hash == token_hash).first()


def save_device_biometric(db: Session, device_biometric: DeviceBiometric) -> DeviceBiometric:
    db.add(device_biometric)
    db.flush()
    return device_biometric
