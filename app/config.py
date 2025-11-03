from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    APP_NAME: str = "Car Service Booking API"
    DEBUG: bool = False
    
    # Database
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/car_service_db"
    
    # DynamoDB (for AWS deployment)
    DYNAMODB_TABLE_NAME: str = "car-service-bookings"
    AWS_REGION: str = "us-east-1"
    
    # API Settings
    API_V1_PREFIX: str = "/api/v1"
    MAX_BOOKINGS_PER_SLOT: int = 3
    
    # CORS
    CORS_ORIGINS: list = ["*"]
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
