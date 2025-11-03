"""
Manual API Testing Script
Run this to test all endpoints of the Car Service Booking API
"""
import requests
from datetime import date, timedelta
import json

BASE_URL = "http://localhost:8000"

def print_section(title):
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60)

def print_response(response):
    print(f"Status Code: {response.status_code}")
    try:
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except:
        print(f"Response: {response.text}")
    print()

def test_health_check():
    print_section("1. Health Check")
    response = requests.get(f"{BASE_URL}/health")
    print_response(response)
    return response.status_code == 200

def test_root_endpoint():
    print_section("2. Root Endpoint")
    response = requests.get(f"{BASE_URL}/")
    print_response(response)
    return response.status_code == 200

def test_get_available_slots():
    print_section("3. Get Available Slots")
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    response = requests.get(f"{BASE_URL}/api/v1/slots/available?service_date={tomorrow}")
    print(f"Checking slots for: {tomorrow}")
    print_response(response)
    return response.status_code == 200

def test_create_booking():
    print_section("4. Create a Booking")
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
    
    print("Booking Data:")
    print(json.dumps(booking_data, indent=2))
    print()
    
    response = requests.post(f"{BASE_URL}/api/v1/bookings", json=booking_data)
    print_response(response)
    
    if response.status_code == 201:
        return response.json()["booking_id"]
    return None

def test_get_booking(booking_id):
    print_section("5. Get Booking by ID")
    print(f"Booking ID: {booking_id}")
    response = requests.get(f"{BASE_URL}/api/v1/bookings/{booking_id}")
    print_response(response)
    return response.status_code == 200

def test_list_all_bookings():
    print_section("6. List All Bookings")
    response = requests.get(f"{BASE_URL}/api/v1/bookings")
    print_response(response)
    return response.status_code == 200

def test_create_multiple_bookings():
    print_section("7. Create Multiple Bookings (Test Slot Capacity)")
    tomorrow = (date.today() + timedelta(days=2)).isoformat()
    
    booking_ids = []
    for i in range(4):  # Try to create 4 bookings (max is 3 per slot)
        booking_data = {
            "customer_name": f"Customer {i+1}",
            "customer_email": f"customer{i+1}@example.com",
            "customer_phone": f"+123456789{i}",
            "car_make": "Honda",
            "car_model": "Civic",
            "car_year": 2021,
            "service_type": "general_maintenance",
            "service_date": tomorrow,
            "time_slot": "10:00",
            "notes": f"Test booking {i+1}"
        }
        
        response = requests.post(f"{BASE_URL}/api/v1/bookings", json=booking_data)
        print(f"Booking {i+1}: Status {response.status_code}")
        
        if response.status_code == 201:
            booking_ids.append(response.json()["booking_id"])
            print(f"  Created: {response.json()['booking_id']}")
        else:
            print(f"  Failed: {response.json().get('detail', 'Unknown error')}")
    
    print(f"\nSuccessfully created {len(booking_ids)} bookings")
    return booking_ids

def test_cancel_booking(booking_id):
    print_section("8. Cancel a Booking")
    print(f"Canceling Booking ID: {booking_id}")
    response = requests.delete(f"{BASE_URL}/api/v1/bookings/{booking_id}")
    print(f"Status Code: {response.status_code}")
    if response.status_code == 204:
        print("Booking successfully canceled!")
    return response.status_code == 204

def test_invalid_booking():
    print_section("9. Test Invalid Booking (Validation)")
    
    invalid_booking = {
        "customer_name": "",  # Empty name (should fail)
        "customer_email": "invalid-email",  # Invalid email
        "customer_phone": "123",  # Invalid phone
        "car_make": "Toyota",
        "car_model": "Camry",
        "car_year": 2020,
        "service_type": "oil_change",
        "service_date": "2025-11-05",
        "time_slot": "09:00"
    }
    
    response = requests.post(f"{BASE_URL}/api/v1/bookings", json=invalid_booking)
    print_response(response)
    return response.status_code == 422  # Validation error expected

def run_all_tests():
    print("\n" + "#"*60)
    print("#  CAR SERVICE BOOKING API - COMPREHENSIVE TEST SUITE")
    print("#"*60)
    
    results = []
    booking_id = None
    multiple_booking_ids = []
    
    # Run tests
    results.append(("Health Check", test_health_check()))
    results.append(("Root Endpoint", test_root_endpoint()))
    results.append(("Get Available Slots", test_get_available_slots()))
    
    booking_id = test_create_booking()
    results.append(("Create Booking", booking_id is not None))
    
    if booking_id:
        results.append(("Get Booking by ID", test_get_booking(booking_id)))
    
    results.append(("List All Bookings", test_list_all_bookings()))
    
    multiple_booking_ids = test_create_multiple_bookings()
    results.append(("Create Multiple Bookings", len(multiple_booking_ids) > 0))
    
    if booking_id:
        results.append(("Cancel Booking", test_cancel_booking(booking_id)))
    
    results.append(("Invalid Booking Validation", test_invalid_booking()))
    
    # Print summary
    print_section("TEST SUMMARY")
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "[PASS]" if result else "[FAIL]"
        print(f"{status} {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n[SUCCESS] All tests passed!")
    else:
        print(f"\n[WARNING] {total - passed} test(s) failed")
    
    return passed == total

if __name__ == "__main__":
    try:
        run_all_tests()
    except requests.exceptions.ConnectionError:
        print("\n[ERROR] Cannot connect to API at http://localhost:8000")
        print("Make sure Docker containers are running: docker-compose up")
    except Exception as e:
        print(f"\n[ERROR] Test failed with exception: {e}")
