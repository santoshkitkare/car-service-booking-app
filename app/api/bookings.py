from fastapi import APIRouter, HTTPException, status
from typing import List
from datetime import date

from app.models.schemas import BookingCreate, BookingResponse, AvailableSlot
from app.db.repo import BookingRepository
from app.services.slots import SlotService

router = APIRouter()
booking_repo = BookingRepository()
slot_service = SlotService()


@router.post("/bookings", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
async def create_booking(booking: BookingCreate):
    """Create a new service booking"""
    # Check if slot is available
    if not await slot_service.is_slot_available(booking.service_date, booking.time_slot):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Selected time slot is not available"
        )
    
    # Create booking
    created_booking = await booking_repo.create_booking(booking)
    return created_booking


@router.get("/bookings/{booking_id}", response_model=BookingResponse)
async def get_booking(booking_id: str):
    """Get booking by ID"""
    booking = await booking_repo.get_booking(booking_id)
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    return booking


@router.get("/bookings", response_model=List[BookingResponse])
async def list_bookings(skip: int = 0, limit: int = 100):
    """List all bookings"""
    bookings = await booking_repo.list_bookings(skip=skip, limit=limit)
    return bookings


@router.delete("/bookings/{booking_id}", status_code=status.HTTP_204_NO_CONTENT)
async def cancel_booking(booking_id: str):
    """Cancel a booking"""
    success = await booking_repo.delete_booking(booking_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    return None


@router.get("/slots/available", response_model=List[AvailableSlot])
async def get_available_slots(service_date: date):
    """Get available time slots for a specific date"""
    slots = await slot_service.get_available_slots(service_date)
    return slots
