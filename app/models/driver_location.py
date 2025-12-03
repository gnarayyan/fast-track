"""Driver location model with PostGIS support"""

from sqlalchemy import Column, Integer, Float, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from geoalchemy2 import Geography
from datetime import datetime
from app.database import Base


class DriverLocation(Base):
    """GPS tracking data for drivers"""
    
    __tablename__ = "driver_locations"
    
    id = Column(Integer, primary_key=True, index=True)
    driver_id = Column(Integer, ForeignKey("drivers.id"), nullable=False, index=True)
    location = Column(Geography(geometry_type='POINT', srid=4326), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    speed = Column(Float, nullable=True)  # km/h
    heading = Column(Float, nullable=True)  # degrees (0-360)
    accuracy = Column(Float, nullable=True)  # meters
    
    # Relationships
    driver = relationship("Driver", back_populates="locations")
    
    # Indexes
    __table_args__ = (
        # Compound index for filtered queries
        Index('idx_driver_timestamp', 'driver_id', 'timestamp'),
        # GiST index for spatial queries (added via migration)
        # Index('idx_driver_location_gist', 'location', postgresql_using='gist'),
    )
    
    def __repr__(self) -> str:
        return f"<DriverLocation(id={self.id}, driver_id={self.driver_id}, timestamp={self.timestamp})>"
