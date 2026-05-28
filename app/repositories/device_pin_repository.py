from sqlalchemy.orm import Session
from app.models.device_pin import DevicePin


def get_device_pin_by_token_hash(db: Session, token_hash: str) -> DevicePin | None:
    return db.query(DevicePin).filter(DevicePin.device_token_hash == token_hash).first()


def save_device_pin(db: Session, device_pin: DevicePin) -> DevicePin:
    db.add(device_pin)
    return device_pin
