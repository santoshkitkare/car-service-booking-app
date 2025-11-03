import os
from typing import Optional
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from app.config import settings

# SQLAlchemy setup
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    echo=settings.DEBUG
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db() -> Session:
    """Dependency for getting database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialize database tables"""
    from app.db.repo import Booking  # Import models here to avoid circular imports
    Base.metadata.create_all(bind=engine)


# DynamoDB client wrapper (optional, for AWS deployment)
class DynamoDBClient:
    def __init__(self):
        self.client = None
        self.table_name = settings.DYNAMODB_TABLE_NAME
        
    def initialize(self):
        """Initialize DynamoDB client for production"""
        import boto3
        self.client = boto3.resource('dynamodb', region_name=settings.AWS_REGION)
        self.table = self.client.Table(self.table_name)
        
    def get_table(self):
        """Get DynamoDB table"""
        if not self.client:
            self.initialize()
        return self.table


# Singleton instances
dynamodb_client = DynamoDBClient()
