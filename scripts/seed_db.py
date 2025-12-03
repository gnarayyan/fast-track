"""Seed database with sample data"""

import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from geoalchemy2.functions import ST_GeogFromText

from app.config import get_settings
from app.models.user import User
from app.models.driver import Driver, DriverStatus
from app.models.driver_location import DriverLocation
from app.models.delivery import Delivery, DeliveryStatus
from app.core.security import get_password_hash

settings = get_settings()


async def seed_data():
    """Seed database with sample data"""
    engine = create_async_engine(settings.database_url, echo=True)
    AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with AsyncSessionLocal() as session:
        print("🌱 Seeding database...")

        # Create admin user
        admin = User(
            email="admin@fasttrack.com",
            hashed_password=get_password_hash("admin123"),
            full_name="Admin User",
            role="ADMIN",
            is_active=True,
        )
        session.add(admin)

        # Create dispatcher user
        dispatcher = User(
            email="dispatcher@fasttrack.com",
            hashed_password=get_password_hash("dispatcher123"),
            full_name="John Dispatcher",
            role="DISPATCHER",
            is_active=True,
        )
        session.add(dispatcher)

        # Create driver users
        driver_users = []
        for i in range(1, 6):
            driver_user = User(
                email=f"driver{i}@fasttrack.com",
                hashed_password=get_password_hash(f"driver{i}123"),
                full_name=f"Driver {i}",
                role="DRIVER",
                is_active=True,
            )
            session.add(driver_user)
            driver_users.append(driver_user)

        await session.commit()

        # Create driver profiles
        drivers = []
        locations = [
            (37.7749, -122.4194),  # San Francisco
            (37.3382, -121.8863),  # San Jose
            (37.8044, -122.2712),  # Oakland
            (37.5485, -121.9886),  # Fremont
            (37.6688, -122.0808),  # Hayward
        ]

        for i, driver_user in enumerate(driver_users):
            driver = Driver(
                user_id=driver_user.id,
                phone=f"+1555000{i+1:04d}",
                vehicle_type="Van" if i % 2 == 0 else "Motorcycle",
                license_plate=f"CA{i+1:04d}XY",
                status=DriverStatus.AVAILABLE,
                max_concurrent_deliveries=3,
            )
            session.add(driver)
            drivers.append(driver)

        # Commit drivers first to get their IDs
        await session.commit()

        # Now add locations with proper driver IDs
        for i, driver in enumerate(drivers):
            lat, lng = locations[i]
            location = DriverLocation(
                driver_id=driver.id,
                location=ST_GeogFromText(f'POINT({lng} {lat})'),
                speed=0.0,
                heading=0.0,
                accuracy=10.0,
            )
            session.add(location)

        await session.commit()

        # Create sample deliveries
        delivery_data = [
            {
                "customer_name": "Alice Johnson",
                "customer_phone": "+15551234567",
                "pickup_address": "123 Market St, San Francisco, CA",
                "pickup_coords": (37.7749, -122.4194),
                "delivery_address": "456 Oak Ave, Oakland, CA",
                "delivery_coords": (37.8044, -122.2712),
                "status": DeliveryStatus.ASSIGNED,
                "driver_id": drivers[0].id,
            },
            {
                "customer_name": "Bob Smith",
                "customer_phone": "+15559876543",
                "pickup_address": "789 Main St, San Jose, CA",
                "pickup_coords": (37.3382, -121.8863),
                "delivery_address": "321 Pine Rd, Fremont, CA",
                "delivery_coords": (37.5485, -121.9886),
                "status": DeliveryStatus.IN_TRANSIT,
                "driver_id": drivers[1].id,
            },
            {
                "customer_name": "Carol White",
                "customer_phone": "+15555551234",
                "pickup_address": "555 Broadway, Oakland, CA",
                "pickup_coords": (37.8044, -122.2712),
                "delivery_address": "777 Sunset Blvd, San Francisco, CA",
                "delivery_coords": (37.7749, -122.4194),
                "status": DeliveryStatus.CREATED,
                "driver_id": None,
            },
        ]

        for i, data in enumerate(delivery_data, 1):
            delivery = Delivery(
                order_number=f"DEL-2025-{i:04d}",
                customer_name=data["customer_name"],
                customer_phone=data["customer_phone"],
                pickup_address=data["pickup_address"],
                pickup_location=ST_GeogFromText(
                    f'POINT({data["pickup_coords"][1]} {data["pickup_coords"][0]})'
                ),
                delivery_address=data["delivery_address"],
                delivery_location=ST_GeogFromText(
                    f'POINT({data["delivery_coords"][1]} {data["delivery_coords"][0]})'
                ),
                status=data["status"],
                driver_id=data["driver_id"],
            )
            session.add(delivery)

        await session.commit()

        print("✅ Database seeded successfully!")
        print("\n📝 Sample credentials:")
        print("   Admin: admin@fasttrack.com / admin123")
        print("   Dispatcher: dispatcher@fasttrack.com / dispatcher123")
        print("   Drivers: driver1@fasttrack.com / driver1123 (through driver5)")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed_data())
