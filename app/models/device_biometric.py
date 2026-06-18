from datetime import datetime, UTC
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Index
from sqlalchemy.orm import relationship
from app.database import Base


class DeviceBiometric(Base):
    __tablename__ = "device_biometrics"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    device_token_hash = Column(String, unique=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(UTC))

    user = relationship("User")

    __table_args__ = (Index("ix_device_biometrics_token_hash", "device_token_hash"),)
