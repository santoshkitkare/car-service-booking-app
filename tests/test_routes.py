import pytest
from fastapi.testclient import TestClient
from datetime import date, timedelta
from app.main import app

client = TestClient(app)


def test_root_endpoint():
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()


def test_health_check():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_create_booking():
    """Test creating a booking"""
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    
    booking_data = {
        "customer_name": "John Doe",
        "customer_email": "john.doe@example.com",
        "customer_phone": "+1234567890",
        "car_make": "Toyota",
        "car_model": "Camry",
        "car_year": 2020,
        "service_type": "oil_change",
        "service_date": tomorrow,
        "time_slot": "09:00",
        "notes": "Please check brakes as well"
    }
    
    response = client.post("/api/v1/bookings", json=booking_data)
    assert response.status_code == 201
    data = response.json()
    assert data["customer_name"] == "John Doe"
    assert "booking_id" in data


def test_get_booking():
    """Test getting a booking by ID"""
    # First create a booking
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    booking_data = {
        "customer_name": "Jane Smith",
        "customer_email": "jane.smith@example.com",
        "customer_phone": "+1234567891",
        "car_make": "Honda",
        "car_model": "Civic",
        "car_year": 2019,
        "service_type": "general_maintenance",
        "service_date": tomorrow,
        "time_slot": "10:00"
    }
    
    create_response = client.post("/api/v1/bookings", json=booking_data)
    booking_id = create_response.json()["booking_id"]
    
    # Now get the booking
    response = client.get(f"/api/v1/bookings/{booking_id}")
    assert response.status_code == 200
    assert response.json()["booking_id"] == booking_id


def test_list_bookings():
    """Test listing all bookings"""
    response = client.get("/api/v1/bookings")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_available_slots():
    """Test getting available slots"""
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    response = client.get(f"/api/v1/slots/available?service_date={tomorrow}")
    assert response.status_code == 200
    slots = response.json()
    assert isinstance(slots, list)
    assert len(slots) > 0


def test_cancel_booking():
    """Test canceling a booking"""
    # First create a booking
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    booking_data = {
        "customer_name": "Bob Johnson",
        "customer_email": "bob.johnson@example.com",
        "customer_phone": "+1234567892",
        "car_make": "Ford",
        "car_model": "F-150",
        "car_year": 2021,
        "service_type": "tire_rotation",
        "service_date": tomorrow,
        "time_slot": "14:00"
    }
    
    create_response = client.post("/api/v1/bookings", json=booking_data)
    booking_id = create_response.json()["booking_id"]
    
    # Now cancel it
    response = client.delete(f"/api/v1/bookings/{booking_id}")
    assert response.status_code == 204
    
    # Verify it's gone
    get_response = client.get(f"/api/v1/bookings/{booking_id}")
    assert get_response.status_code == 404
