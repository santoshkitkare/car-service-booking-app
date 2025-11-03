from typing import List, Optional
from datetime import datetime
import uuid
from sqlalchemy.orm import Session
from sqlalchemy import Column, String, Integer, DateTime, Date, Text
from app.db.client import Base, SessionLocal
from app.models.schemas import BookingCreate, BookingResponse


class Booking(Base):
    """SQLAlchemy model for bookings"""
    __tablename__ = "bookings"

    booking_id = Column(String, primary_key=True, index=True)
    customer_name = Column(String(100), nullable=False)
    customer_email = Column(String(255), nullable=False)
    customer_phone = Column(String(20), nullable=False)
    car_make = Column(String(50), nullable=False)
    car_model = Column(String(50), nullable=False)
    car_year = Column(Integer, nullable=False)
    service_type = Column(String(50), nullable=False)
    service_date = Column(Date, nullable=False, index=True)
    time_slot = Column(String(10), nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=True, onupdate=datetime.utcnow)


class BookingRepository:
    """Repository for booking operations"""
    
    def __init__(self):
        self.db: Optional[Session] = None
    
    def _get_db(self) -> Session:
        """Get database session"""
        if not self.db:
            self.db = SessionLocal()
        return self.db
    
    async def create_booking(self, booking_data: BookingCreate) -> BookingResponse:
        """Create a new booking"""
        db = self._get_db()
        
        booking_id = str(uuid.uuid4())
        db_booking = Booking(
            booking_id=booking_id,
            customer_name=booking_data.customer_name,
            customer_email=booking_data.customer_email,
            customer_phone=booking_data.customer_phone,
            car_make=booking_data.car_make,
            car_model=booking_data.car_model,
            car_year=booking_data.car_year,
            service_type=booking_data.service_type.value,
            service_date=booking_data.service_date,
            time_slot=booking_data.time_slot.value,
            notes=booking_data.notes,
            created_at=datetime.utcnow()
        )
        
        db.add(db_booking)
        db.commit()
        db.refresh(db_booking)
        
        return self._to_response(db_booking)
    
    async def get_booking(self, booking_id: str) -> Optional[BookingResponse]:
        """Get booking by ID"""
        db = self._get_db()
        booking = db.query(Booking).filter(Booking.booking_id == booking_id).first()
        
        if booking:
            return self._to_response(booking)
        return None
    
    async def list_bookings(self, skip: int = 0, limit: int = 100) -> List[BookingResponse]:
        """List all bookings"""
        db = self._get_db()
        bookings = db.query(Booking).offset(skip).limit(limit).all()
        return [self._to_response(b) for b in bookings]
    
    async def delete_booking(self, booking_id: str) -> bool:
        """Delete a booking"""
        db = self._get_db()
        booking = db.query(Booking).filter(Booking.booking_id == booking_id).first()
        
        if booking:
            db.delete(booking)
            db.commit()
            return True
        return False
    
    async def get_bookings_by_date_and_slot(self, service_date, time_slot: str) -> List[BookingResponse]:
        """Get bookings for a specific date and time slot"""
        db = self._get_db()
        bookings = db.query(Booking).filter(
            Booking.service_date == service_date,
            Booking.time_slot == time_slot
        ).all()
        return [self._to_response(b) for b in bookings]
    
    def _to_response(self, booking: Booking) -> BookingResponse:
        """Convert DB model to response schema"""
        return BookingResponse(
            booking_id=booking.booking_id,
            customer_name=booking.customer_name,
            customer_email=booking.customer_email,
            customer_phone=booking.customer_phone,
            car_make=booking.car_make,
            car_model=booking.car_model,
            car_year=booking.car_year,
            service_type=booking.service_type,
            service_date=booking.service_date,
            time_slot=booking.time_slot,
            notes=booking.notes,
            created_at=booking.created_at,
            updated_at=booking.updated_at
        )
