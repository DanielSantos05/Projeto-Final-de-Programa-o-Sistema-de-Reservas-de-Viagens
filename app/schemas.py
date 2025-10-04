from __future__ import annotations

from datetime import date, datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict, EmailStr


# -------------------- Auth / Users --------------------
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    phone: Optional[str] = None


class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    phone: Optional[str] = None
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    user_id: Optional[int] = None


# -------------------- Catalog --------------------
class FlightOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    origin: str
    destination: str
    airline: str
    departure_datetime: datetime
    arrival_datetime: datetime
    price: float
    available_seats: int


class HotelOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    location: str
    nightly_price: float
    star_rating: int
    available_rooms: int


class VehicleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company: str
    location: str
    vehicle_type: str
    price_per_day: float
    available_units: int


# -------------------- Booking --------------------
class BookingRequest(BaseModel):
    booking_type: Literal["flight", "hotel", "vehicle"]
    item_id: int
    start_date: Optional[date] = None
    end_date: Optional[date] = None


class BookingBundleCreate(BaseModel):
    bookings: List[BookingRequest]


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_type: str
    item_id: int
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    status: str
    created_at: datetime
