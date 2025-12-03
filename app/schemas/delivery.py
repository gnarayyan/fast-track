"""Delivery schemas"""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from app.models.delivery import DeliveryStatus


class DeliveryBase(BaseModel):
    """Base delivery schema"""
    customer_name: str = Field(min_length=1, max_length=255)
    customer_phone: str = Field(min_length=10, max_length=20)
    pickup_address: str = Field(min_length=1, max_length=500)
    delivery_address: str = Field(min_length=1, max_length=500)


class DeliveryCreate(DeliveryBase):
    """Schema for creating a delivery"""
    pickup_lat: float = Field(ge=-90, le=90)
    pickup_lng: float = Field(ge=-180, le=180)
    delivery_lat: float = Field(ge=-90, le=90)
    delivery_lng: float = Field(ge=-180, le=180)


class DeliveryUpdate(BaseModel):
    """Schema for updating delivery status"""
    status: DeliveryStatus
    driver_id: Optional[int] = None


class DeliveryResponse(DeliveryBase):
    """Schema for delivery response"""
    id: int
    order_number: str
    status: DeliveryStatus
    driver_id: Optional[int]
    driver_name: Optional[str] = None
    estimated_delivery_time: Optional[datetime]
    created_at: datetime
    updated_at: Optional[datetime]
    
    model_config = {"from_attributes": True}


class DeliveryListResponse(BaseModel):
    """Schema for paginated delivery list"""
    deliveries: list[DeliveryResponse]
    total: int
    page: int
    page_size: int
