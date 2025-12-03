"""Driver management endpoints"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text
from typing import Optional

from app.database import get_db
from app.models.user import User
from app.models.driver import Driver, DriverStatus
from app.schemas.driver import DriverCreate, DriverResponse, DriverUpdate, NearbyDriversResponse, DriverNearby
from app.core.security import get_current_user, require_roles
from app.config import get_settings

router = APIRouter()
settings = get_settings()


@router.post("", response_model=DriverResponse, status_code=status.HTTP_201_CREATED)
async def create_driver(
    driver_in: DriverCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(["ADMIN", "DISPATCHER"]))
) -> DriverResponse:
    """
    Create driver profile.
    
    - **user_id**: User account ID
    - **phone**: Driver phone number
    - **vehicle_type**: Type of vehicle
    - **license_plate**: Vehicle license plate
    """
    # Check if user exists and doesn't already have driver profile
    result = await db.execute(select(User).where(User.id == driver_in.user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    if user.role != "DRIVER":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User must have DRIVER role"
        )
    
    # Check if driver profile already exists
    result = await db.execute(select(Driver).where(Driver.user_id == driver_in.user_id))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Driver profile already exists for this user"
        )
    
    # Create driver profile
    db_driver = Driver(**driver_in.model_dump())
    db.add(db_driver)
    await db.commit()
    await db.refresh(db_driver)
    
    return db_driver


@router.get("/nearby", response_model=NearbyDriversResponse)
async def get_nearby_drivers(
    latitude: float = Query(ge=-90, le=90),
    longitude: float = Query(ge=-180, le=180),
    radius_km: float = Query(default=5.0, ge=0.1, le=50.0),
    status: Optional[DriverStatus] = Query(default=DriverStatus.AVAILABLE),
    limit: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> NearbyDriversResponse:
    """
    Find nearby drivers within specified radius.
    
    - **latitude**: Search center latitude
    - **longitude**: Search center longitude
    - **radius_km**: Search radius in kilometers (max 50km)
    - **status**: Filter by driver status (AVAILABLE, BUSY, OFFLINE)
    - **limit**: Maximum number of results
    """
    point = f'POINT({longitude} {latitude})'
    
    # Query nearby drivers with PostGIS
    query = text("""
        SELECT 
            d.id as driver_id,
            u.full_name as name,
            ST_Distance(dl.location::geography, ST_GeogFromText(:point)) / 1000 as distance_km,
            d.status,
            COUNT(DISTINCT deliv.id) FILTER (
                WHERE deliv.status IN ('ASSIGNED', 'ACCEPTED', 'PICKED_UP', 'IN_TRANSIT')
            ) as current_deliveries,
            ST_Y(dl.location::geometry) as lat,
            ST_X(dl.location::geometry) as lng
        FROM drivers d
        INNER JOIN users u ON d.user_id = u.id
        INNER JOIN LATERAL (
            SELECT location 
            FROM driver_locations 
            WHERE driver_id = d.id 
            ORDER BY timestamp DESC 
            LIMIT 1
        ) dl ON true
        LEFT JOIN deliveries deliv ON deliv.driver_id = d.id
        WHERE 
            (:status IS NULL OR d.status = :status)
            AND ST_DWithin(
                dl.location::geography,
                ST_GeogFromText(:point),
                :radius_meters
            )
        GROUP BY d.id, u.full_name, dl.location, d.status
        ORDER BY distance_km
        LIMIT :limit
    """)
    
    result = await db.execute(
        query,
        {
            "point": point,
            "radius_meters": radius_km * 1000,
            "status": status.value if status else None,
            "limit": limit
        }
    )
    
    rows = result.fetchall()
    
    drivers = [
        DriverNearby(
            driver_id=row.driver_id,
            name=row.name,
            distance_km=round(row.distance_km, 2),
            status=DriverStatus(row.status),
            current_deliveries=row.current_deliveries,
            location={"lat": row.lat, "lng": row.lng}
        )
        for row in rows
    ]
    
    return NearbyDriversResponse(drivers=drivers, total=len(drivers))


@router.get("/{driver_id}", response_model=DriverResponse)
async def get_driver(
    driver_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> DriverResponse:
    """Get driver details by ID"""
    result = await db.execute(select(Driver).where(Driver.id == driver_id))
    driver = result.scalar_one_or_none()
    
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Driver not found"
        )
    
    # Drivers can only view their own profile unless admin/dispatcher
    if current_user.role == "DRIVER":
        if not current_user.driver_profile or current_user.driver_profile.id != driver_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    return driver


@router.patch("/{driver_id}", response_model=DriverResponse)
async def update_driver(
    driver_id: int,
    driver_update: DriverUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> DriverResponse:
    """Update driver profile"""
    result = await db.execute(select(Driver).where(Driver.id == driver_id))
    driver = result.scalar_one_or_none()
    
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Driver not found"
        )
    
    # Drivers can only update their own profile
    if current_user.role == "DRIVER":
        if not current_user.driver_profile or current_user.driver_profile.id != driver_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    # Update fields
    update_data = driver_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(driver, field, value)
    
    await db.commit()
    await db.refresh(driver)
    
    return driver
