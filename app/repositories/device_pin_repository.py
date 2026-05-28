from sqlalchemy.orm import Session
from app.models.device_pin import DevicePin


def get_device_pin(db: Session, device_id: str) -> DevicePin | None:
    return db.query(DevicePin).filter(DevicePin.device_id == device_id).first()


def get_device_pin_by_user_and_device(db: Session, user_id: int, device_id: str) -> DevicePin | None:
    return db.query(DevicePin).filter(
        DevicePin.user_id == user_id,
        DevicePin.device_id == device_id,
    ).first()


def save_device_pin(db: Session, device_pin: DevicePin) -> DevicePin:
    db.add(device_pin)
    return device_pin
