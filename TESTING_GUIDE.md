# Testing Guide - Car Service Booking API

## Prerequisites

Ensure the application is running:
```powershell
docker-compose up -d
docker ps  # Verify containers are running
```

---

## 1. Interactive API Testing (Recommended)

### **Swagger UI (Browser)**
Open in your browser:
```
http://localhost:8000/docs
```

**Features:**
- Visual interface for all endpoints
- Try out requests directly
- See request/response schemas
- No coding required

**How to use:**
1. Click on any endpoint (e.g., `POST /api/v1/bookings`)
2. Click "Try it out"
3. Fill in the request body
4. Click "Execute"
5. See the response below

---

## 2. Automated Test Script

Run the comprehensive test suite:
```powershell
python test_api_manual.py
```

**This tests:**
- ✅ Health check endpoint
- ✅ Root endpoint
- ✅ Get available slots
- ✅ Create booking
- ✅ Get booking by ID
- ✅ List all bookings
- ✅ Slot capacity limits
- ✅ Cancel booking
- ✅ Input validation

---

## 3. Manual API Testing (PowerShell)

### **Health Check**
```powershell
curl http://localhost:8000/health
```

### **Get Available Slots**
```powershell
curl "http://localhost:8000/api/v1/slots/available?service_date=2025-11-05"
```

### **Create a Booking**
```powershell
$booking = @{
    customer_name = "John Doe"
    customer_email = "john@example.com"
    customer_phone = "+1234567890"
    car_make = "Toyota"
    car_model = "Camry"
    car_year = 2020
    service_type = "oil_change"
    service_date = "2025-11-05"
    time_slot = "09:00"
    notes = "Please check brakes"
} | ConvertTo-Json

Invoke-RestMethod -Method Post -Uri "http://localhost:8000/api/v1/bookings" -Body $booking -ContentType "application/json"
```

### **List All Bookings**
```powershell
curl http://localhost:8000/api/v1/bookings
```

### **Get Specific Booking**
```powershell
# Replace {booking_id} with actual ID
curl http://localhost:8000/api/v1/bookings/{booking_id}
```

### **Cancel Booking**
```powershell
# Replace {booking_id} with actual ID
Invoke-RestMethod -Method Delete -Uri "http://localhost:8000/api/v1/bookings/{booking_id}"
```

---

## 4. Database Testing

### **Connect to PostgreSQL**
```powershell
docker exec -it car_service_db psql -U postgres -d car_service_db
```

### **SQL Queries**
```sql
-- List all bookings
SELECT * FROM bookings;

-- Count bookings by date
SELECT service_date, COUNT(*) 
FROM bookings 
GROUP BY service_date;

-- Check slot capacity
SELECT service_date, time_slot, COUNT(*) as bookings
FROM bookings
GROUP BY service_date, time_slot
ORDER BY service_date, time_slot;

-- Exit
\q
```

### **Python Database Test**
```powershell
python test_db_connection.py
```

---

## 5. Unit Tests (Inside Docker)

Run pytest inside the API container:
```powershell
docker exec car_service_api pytest tests/ -v
```

---

## 6. Test Scenarios

### **Scenario 1: Happy Path**
1. Check available slots for tomorrow
2. Create a booking for an available slot
3. Verify booking was created (get by ID)
4. List all bookings
5. Cancel the booking

### **Scenario 2: Slot Capacity**
1. Create 3 bookings for the same date/time
2. Try to create a 4th booking (should fail)
3. Check available slots (should show unavailable)

### **Scenario 3: Validation**
1. Try to create booking with invalid email (should fail)
2. Try to create booking with empty name (should fail)
3. Try to create booking with invalid phone (should fail)

### **Scenario 4: Edge Cases**
1. Try to get non-existent booking (should return 404)
2. Try to cancel already canceled booking (should return 404)
3. Check slots for past date (should work but show all available)

---

## 7. Load Testing (Optional)

For performance testing, use tools like:

### **Apache Bench**
```powershell
ab -n 100 -c 10 http://localhost:8000/health
```

### **Locust (Python)**
```powershell
pip install locust
# Create locustfile.py and run
locust -f locustfile.py --host=http://localhost:8000
```

---

## 8. Monitoring & Logs

### **View API Logs**
```powershell
docker logs car_service_api -f
```

### **View Database Logs**
```powershell
docker logs car_service_db -f
```

### **Check Container Status**
```powershell
docker ps
docker stats
```

---

## Expected Results

### **Successful Booking Response (201)**
```json
{
  "booking_id": "uuid-here",
  "customer_name": "John Doe",
  "customer_email": "john@example.com",
  "customer_phone": "+1234567890",
  "car_make": "Toyota",
  "car_model": "Camry",
  "car_year": 2020,
  "service_type": "oil_change",
  "service_date": "2025-11-05",
  "time_slot": "09:00",
  "notes": "Please check brakes",
  "created_at": "2025-11-03T10:00:00",
  "updated_at": null
}
```

### **Available Slots Response (200)**
```json
[
  {
    "time_slot": "09:00",
    "available": true,
    "bookings_count": 0
  },
  ...
]
```

### **Validation Error (422)**
```json
{
  "detail": [
    {
      "type": "value_error",
      "loc": ["body", "customer_email"],
      "msg": "value is not a valid email address",
      "input": "invalid-email"
    }
  ]
}
```

---

## Troubleshooting

### **API not responding**
```powershell
docker ps  # Check if containers are running
docker-compose restart
```

### **Database connection error**
```powershell
docker logs car_service_db
docker exec car_service_db pg_isready -U postgres
```

### **Clear all test data**
```powershell
docker exec car_service_db psql -U postgres -d car_service_db -c "TRUNCATE TABLE bookings;"
```

### **Restart everything**
```powershell
docker-compose down
docker-compose up -d
docker exec car_service_api python -c "from app.db.client import init_db; init_db()"
```

---

## Quick Test Checklist

- [ ] Containers are running (`docker ps`)
- [ ] Health check passes (`curl http://localhost:8000/health`)
- [ ] Swagger UI loads (`http://localhost:8000/docs`)
- [ ] Can create a booking
- [ ] Can retrieve booking by ID
- [ ] Can list all bookings
- [ ] Can check available slots
- [ ] Can cancel a booking
- [ ] Validation works (try invalid data)
- [ ] Slot capacity limit works (max 3 per slot)
- [ ] Database connection works (`python test_db_connection.py`)

---

## Summary

**Easiest way to test:** Open `http://localhost:8000/docs` in your browser!

**Automated testing:** Run `python test_api_manual.py`

**Database testing:** Run `python test_db_connection.py`

All tests should pass if the application is set up correctly. 🎉
