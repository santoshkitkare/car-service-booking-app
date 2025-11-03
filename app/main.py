from fastapi import FastAPI
from app.api import bookings
from app.config import settings

app = FastAPI(
    title="Car Service Booking API",
    description="API for booking car service appointments",
    version="1.0.0"
)

# Include routers
app.include_router(bookings.router, prefix="/api/v1", tags=["bookings"])


@app.get("/")
async def root():
    return {"message": "Car Service Booking API", "version": "1.0.0"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
