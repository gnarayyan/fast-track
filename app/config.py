"""Application configuration management"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # Application
    app_name: str = "FastTrack"
    app_version: str = "0.1.0"
    debug: bool = False
    
    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    workers: int = 4
    
    # Database
    database_url: str = "postgresql+asyncpg://user:pass@localhost:5432/fasttrack"
    db_pool_size: int = 10
    db_max_overflow: int = 50
    db_pool_recycle: int = 3600
    
    # Redis
    redis_url: str = "redis://localhost:6379"
    redis_cache_ttl: int = 60
    
    # Kafka
    kafka_bootstrap_servers: str = "localhost:9092"
    kafka_gps_topic: str = "gps-updates"
    
    # Authentication
    jwt_secret_key: str = "your-secret-key-change-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7
    
    # Security
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:8000"]
    rate_limit_per_minute: int = 100
    
    # Monitoring
    sentry_dsn: str | None = None
    enable_prometheus: bool = True
    
    # GPS Settings
    max_gps_updates_per_second: int = 1
    nearby_driver_default_radius_km: float = 5.0
    nearby_driver_max_radius_km: float = 50.0


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
