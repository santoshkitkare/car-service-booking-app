import pytest
from datetime import date, timedelta
from app.db.repo import BookingRepository
from app.models.schemas import BookingCreate, ServiceType, TimeSlot


@pytest.fixture
def booking_repo():
    """Fixture for booking repository"""
    return BookingRepository()


@pytest.fixture
def sample_booking_data():
    """Fixture for sample booking data"""
    tomorrow = date.today() + timedelta(days=1)
    return BookingCreate(
        customer_name="Test User",
        customer_email="test@example.com",
        customer_phone="+1234567890",
        car_make="Toyota",
        car_model="Corolla",
        car_year=2020,
        service_type=ServiceType.OIL_CHANGE,
        service_date=tomorrow,
        time_slot=TimeSlot.SLOT_09_00,
        notes="Test booking"
    )


@pytest.mark.asyncio
async def test_create_booking(booking_repo, sample_booking_data):
    """Test creating a booking in repository"""
    booking = await booking_repo.create_booking(sample_booking_data)
    
    assert booking.booking_id is not None
    assert booking.customer_name == sample_booking_data.customer_name
    assert booking.customer_email == sample_booking_data.customer_email
    assert booking.created_at is not None


@pytest.mark.asyncio
async def test_get_booking(booking_repo, sample_booking_data):
    """Test retrieving a booking"""
    created_booking = await booking_repo.create_booking(sample_booking_data)
    
    retrieved_booking = await booking_repo.get_booking(created_booking.booking_id)
    
    assert retrieved_booking is not None
    assert retrieved_booking.booking_id == created_booking.booking_id
    assert retrieved_booking.customer_name == created_booking.customer_name


@pytest.mark.asyncio
async def test_list_bookings(booking_repo, sample_booking_data):
    """Test listing bookings"""
    await booking_repo.create_booking(sample_booking_data)
    
    bookings = await booking_repo.list_bookings()
    
    assert isinstance(bookings, list)
    assert len(bookings) > 0


@pytest.mark.asyncio
async def test_delete_booking(booking_repo, sample_booking_data):
    """Test deleting a booking"""
    created_booking = await booking_repo.create_booking(sample_booking_data)
    
    success = await booking_repo.delete_booking(created_booking.booking_id)
    assert success is True
    
    deleted_booking = await booking_repo.get_booking(created_booking.booking_id)
    assert deleted_booking is None


@pytest.mark.asyncio
async def test_get_bookings_by_date_and_slot(booking_repo, sample_booking_data):
    """Test getting bookings by date and time slot"""
    await booking_repo.create_booking(sample_booking_data)
    
    bookings = await booking_repo.get_bookings_by_date_and_slot(
        sample_booking_data.service_date,
        sample_booking_data.time_slot.value
    )
    
    assert isinstance(bookings, list)
    assert len(bookings) > 0
    assert bookings[0].service_date == sample_booking_data.service_date
