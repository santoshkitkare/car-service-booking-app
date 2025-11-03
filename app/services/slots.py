from typing import List
from datetime import date
from app.models.schemas import TimeSlot, AvailableSlot
from app.db.repo import BookingRepository


class SlotService:
    """Service for managing time slot availability"""
    
    def __init__(self, max_bookings_per_slot: int = 3):
        self.max_bookings_per_slot = max_bookings_per_slot
        self.booking_repo = BookingRepository()
    
    async def get_available_slots(self, service_date: date) -> List[AvailableSlot]:
        """Get all available slots for a given date"""
        available_slots = []
        
        for slot in TimeSlot:
            bookings = await self.booking_repo.get_bookings_by_date_and_slot(
                service_date, slot.value
            )
            bookings_count = len(bookings)
            is_available = bookings_count < self.max_bookings_per_slot
            
            available_slots.append(AvailableSlot(
                time_slot=slot,
                available=is_available,
                bookings_count=bookings_count
            ))
        
        return available_slots
    
    async def is_slot_available(self, service_date: date, time_slot: TimeSlot) -> bool:
        """Check if a specific slot is available"""
        bookings = await self.booking_repo.get_bookings_by_date_and_slot(
            service_date, time_slot.value
        )
        return len(bookings) < self.max_bookings_per_slot
