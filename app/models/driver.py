"""Driver model"""

from sqlalchemy import Column, Integer, String, DateTime, Enum, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.database import Base


class DriverStatus(str, enum.Enum):
    """Driver availability status"""
    AVAILABLE = "AVAILABLE"
    BUSY = "BUSY"
    OFFLINE = "OFFLINE"


class Driver(Base):
    """Driver profile model"""
    
    __tablename__ = "drivers"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    phone = Column(String(20), nullable=False)
    vehicle_type = Column(String(50), nullable=False)
    license_plate = Column(String(20), nullable=False)
    status = Column(Enum(DriverStatus), default=DriverStatus.OFFLINE, nullable=False, index=True)
    max_concurrent_deliveries = Column(Integer, default=3, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="driver_profile")
    deliveries = relationship("Delivery", back_populates="driver", lazy="selectin")
    locations = relationship("DriverLocation", back_populates="driver", lazy="dynamic")
    
    def __repr__(self) -> str:
        return f"<Driver(id={self.id}, status='{self.status.value}')>"
