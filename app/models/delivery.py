"""Delivery model"""

from sqlalchemy import Column, Integer, String, DateTime, Enum, ForeignKey
from sqlalchemy.orm import relationship
from geoalchemy2 import Geography
from datetime import datetime
import enum
from app.database import Base


class DeliveryStatus(str, enum.Enum):
    """Delivery workflow states"""
    CREATED = "CREATED"
    ASSIGNED = "ASSIGNED"
    ACCEPTED = "ACCEPTED"
    PICKED_UP = "PICKED_UP"
    IN_TRANSIT = "IN_TRANSIT"
    DELIVERED = "DELIVERED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class Delivery(Base):
    """Delivery order model"""
    
    __tablename__ = "deliveries"
    
    id = Column(Integer, primary_key=True, index=True)
    order_number = Column(String(50), unique=True, index=True, nullable=False)
    customer_name = Column(String(255), nullable=False)
    customer_phone = Column(String(20), nullable=False)
    
    # Pickup location
    pickup_address = Column(String(500), nullable=False)
    pickup_location = Column(Geography(geometry_type='POINT', srid=4326), nullable=False)
    
    # Delivery location
    delivery_address = Column(String(500), nullable=False)
    delivery_location = Column(Geography(geometry_type='POINT', srid=4326), nullable=False)
    
    # Status and assignment
    status = Column(Enum(DeliveryStatus), default=DeliveryStatus.CREATED, nullable=False, index=True)
    driver_id = Column(Integer, ForeignKey("drivers.id"), nullable=True)
    
    # Timestamps
    assigned_at = Column(DateTime, nullable=True)
    picked_up_at = Column(DateTime, nullable=True)
    delivered_at = Column(DateTime, nullable=True)
    estimated_delivery_time = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    driver = relationship("Driver", back_populates="deliveries")
    
    def __repr__(self) -> str:
        return f"<Delivery(id={self.id}, order_number='{self.order_number}', status='{self.status.value}')>"
