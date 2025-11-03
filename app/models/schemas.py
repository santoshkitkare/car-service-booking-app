from pydantic import BaseModel, Field, EmailStr
from datetime import date, datetime
from typing import Optional
from enum import Enum


class ServiceType(str, Enum):
    OIL_CHANGE = "oil_change"
    TIRE_ROTATION = "tire_rotation"
    BRAKE_INSPECTION = "brake_inspection"
    GENERAL_MAINTENANCE = "general_maintenance"
    FULL_SERVICE = "full_service"


class TimeSlot(str, Enum):
    SLOT_09_00 = "09:00"
    SLOT_10_00 = "10:00"
    SLOT_11_00 = "11:00"
    SLOT_12_00 = "12:00"
    SLOT_13_00 = "13:00"
    SLOT_14_00 = "14:00"
    SLOT_15_00 = "15:00"
    SLOT_16_00 = "16:00"
    SLOT_17_00 = "17:00"


class BookingBase(BaseModel):
    customer_name: str = Field(..., min_length=1, max_length=100)
    customer_email: EmailStr
    customer_phone: str = Field(..., pattern=r"^\+?[1-9]\d{1,14}$")
    car_make: str = Field(..., min_length=1, max_length=50)
    car_model: str = Field(..., min_length=1, max_length=50)
    car_year: int = Field(..., ge=1900, le=2100)
    service_type: ServiceType
    service_date: date
    time_slot: TimeSlot
    notes: Optional[str] = Field(None, max_length=500)


class BookingCreate(BookingBase):
    pass


class BookingResponse(BookingBase):
    booking_id: str
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class AvailableSlot(BaseModel):
    time_slot: TimeSlot
    available: bool
    bookings_count: int = 0
