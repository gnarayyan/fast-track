"""GPS update schemas"""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class GPSUpdateCreate(BaseModel):
    """Schema for GPS location update"""
    latitude: float = Field(ge=-90, le=90, description="Latitude in decimal degrees")
    longitude: float = Field(ge=-180, le=180, description="Longitude in decimal degrees")
    speed: Optional[float] = Field(None, ge=0, le=200, description="Speed in km/h")
    heading: Optional[float] = Field(None, ge=0, lt=360, description="Heading in degrees")
    accuracy: Optional[float] = Field(None, ge=0, description="GPS accuracy in meters")
    timestamp: Optional[datetime] = None  # Auto-generated if not provided


class GPSUpdateResponse(BaseModel):
    """Schema for GPS update acknowledgment"""
    driver_id: int
    status: str
    message: str
    timestamp: datetime
