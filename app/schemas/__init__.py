"""Pydantic schemas for API validation and serialization"""

from app.schemas.auth import Token, TokenData, UserLogin
from app.schemas.user import UserCreate, UserResponse, UserUpdate
from app.schemas.driver import DriverCreate, DriverResponse, DriverUpdate, DriverNearby, NearbyDriversResponse
from app.schemas.gps import GPSUpdateCreate, GPSUpdateResponse
from app.schemas.delivery import DeliveryCreate, DeliveryResponse, DeliveryUpdate, DeliveryListResponse

__all__ = [
    # Auth
    "Token",
    "TokenData",
    "UserLogin",
    # User
    "UserCreate",
    "UserResponse",
    "UserUpdate",
    # Driver
    "DriverCreate",
    "DriverResponse",
    "DriverUpdate",
    "DriverNearby",
    "NearbyDriversResponse",
    # GPS
    "GPSUpdateCreate",
    "GPSUpdateResponse",
    # Delivery
    "DeliveryCreate",
    "DeliveryResponse",
    "DeliveryUpdate",
    "DeliveryListResponse",
]
