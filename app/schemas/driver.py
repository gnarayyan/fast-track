"""Driver schemas"""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from app.models.driver import DriverStatus


class DriverBase(BaseModel):
    """Base driver schema"""
    phone: str = Field(min_length=10, max_length=20)
    vehicle_type: str = Field(min_length=1, max_length=50)
    license_plate: str = Field(min_length=1, max_length=20)


class DriverCreate(DriverBase):
    """Schema for creating driver profile"""
    user_id: int
    max_concurrent_deliveries: int = Field(default=3, ge=1, le=10)


class DriverUpdate(BaseModel):
    """Schema for updating driver"""
    phone: Optional[str] = Field(None, min_length=10, max_length=20)
    vehicle_type: Optional[str] = Field(None, min_length=1, max_length=50)
    license_plate: Optional[str] = Field(None, min_length=1, max_length=20)
    status: Optional[DriverStatus] = None
    max_concurrent_deliveries: Optional[int] = Field(None, ge=1, le=10)


class DriverResponse(DriverBase):
    """Schema for driver response"""
    id: int
    user_id: int
    status: DriverStatus
    max_concurrent_deliveries: int
    created_at: datetime
    
    model_config = {"from_attributes": True}


class DriverNearby(BaseModel):
    """Schema for nearby driver search result"""
    driver_id: int
    name: str
    distance_km: float
    status: DriverStatus
    current_deliveries: int
    location: dict  # {"lat": float, "lng": float}


class NearbyDriversResponse(BaseModel):
    """Schema for nearby drivers search response"""
    drivers: list[DriverNearby]
    total: int
