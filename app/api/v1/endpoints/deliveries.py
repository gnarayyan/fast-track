"""Delivery management endpoints"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from geoalchemy2.functions import ST_GeogFromText
from typing import Optional
import secrets

from app.database import get_db
from app.models.user import User
from app.models.delivery import Delivery, DeliveryStatus
from app.schemas.delivery import DeliveryCreate, DeliveryResponse, DeliveryUpdate, DeliveryListResponse
from app.core.security import get_current_user, require_roles

router = APIRouter()


def generate_order_number() -> str:
    """Generate unique order number"""
    return f"DEL-{secrets.token_hex(6).upper()}"


@router.post("", response_model=DeliveryResponse, status_code=status.HTTP_201_CREATED)
async def create_delivery(
    delivery_in: DeliveryCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(["DISPATCHER", "ADMIN"]))
) -> DeliveryResponse:
    """
    Create new delivery (Dispatcher/Admin only).
    
    - **customer_name**: Customer name
    - **customer_phone**: Customer phone
    - **pickup_address**: Pickup address
    - **pickup_lat/lng**: Pickup coordinates
    - **delivery_address**: Delivery address
    - **delivery_lat/lng**: Delivery coordinates
    """
    # Create PostGIS POINT geography
    pickup_point = f'POINT({delivery_in.pickup_lng} {delivery_in.pickup_lat})'
    delivery_point = f'POINT({delivery_in.delivery_lng} {delivery_in.delivery_lat})'
    
    # Create delivery
    db_delivery = Delivery(
        order_number=generate_order_number(),
        customer_name=delivery_in.customer_name,
        customer_phone=delivery_in.customer_phone,
        pickup_address=delivery_in.pickup_address,
        pickup_location=ST_GeogFromText(pickup_point),
        delivery_address=delivery_in.delivery_address,
        delivery_location=ST_GeogFromText(delivery_point),
        status=DeliveryStatus.CREATED
    )
    
    db.add(db_delivery)
    await db.commit()
    await db.refresh(db_delivery)
    
    return db_delivery


@router.get("", response_model=DeliveryListResponse)
async def list_deliveries(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    status: Optional[DeliveryStatus] = None,
    driver_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> DeliveryListResponse:
    """
    List deliveries with pagination and filtering.
    
    - **page**: Page number (starts at 1)
    - **page_size**: Items per page (max 100)
    - **status**: Filter by delivery status
    - **driver_id**: Filter by driver ID
    """
    # Build query
    query = select(Delivery)
    
    # Apply filters
    if status:
        query = query.where(Delivery.status == status)
    
    if driver_id:
        query = query.where(Delivery.driver_id == driver_id)
    
    # Drivers can only see their own deliveries
    if current_user.role == "DRIVER" and current_user.driver_profile:
        query = query.where(Delivery.driver_id == current_user.driver_profile.id)
    
    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar_one()
    
    # Apply pagination
    query = query.offset((page - 1) * page_size).limit(page_size)
    query = query.order_by(Delivery.created_at.desc())
    
    result = await db.execute(query)
    deliveries = result.scalars().all()
    
    return DeliveryListResponse(
        deliveries=deliveries,
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/{delivery_id}", response_model=DeliveryResponse)
async def get_delivery(
    delivery_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> DeliveryResponse:
    """Get delivery details by ID"""
    result = await db.execute(select(Delivery).where(Delivery.id == delivery_id))
    delivery = result.scalar_one_or_none()
    
    if not delivery:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Delivery not found"
        )
    
    # Check access permissions
    if current_user.role == "DRIVER":
        if not current_user.driver_profile or delivery.driver_id != current_user.driver_profile.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    return delivery


@router.patch("/{delivery_id}/status", response_model=DeliveryResponse)
async def update_delivery_status(
    delivery_id: int,
    delivery_update: DeliveryUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> DeliveryResponse:
    """Update delivery status"""
    result = await db.execute(select(Delivery).where(Delivery.id == delivery_id))
    delivery = result.scalar_one_or_none()
    
    if not delivery:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Delivery not found"
        )
    
    # Check permissions
    if current_user.role == "DRIVER":
        if not current_user.driver_profile or delivery.driver_id != current_user.driver_profile.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    # Update status
    delivery.status = delivery_update.status
    
    # Update timestamps based on status
    from datetime import datetime
    if delivery_update.status == DeliveryStatus.ASSIGNED:
        delivery.assigned_at = datetime.utcnow()
    elif delivery_update.status == DeliveryStatus.PICKED_UP:
        delivery.picked_up_at = datetime.utcnow()
    elif delivery_update.status == DeliveryStatus.DELIVERED:
        delivery.delivered_at = datetime.utcnow()
    
    await db.commit()
    await db.refresh(delivery)
    
    return delivery
