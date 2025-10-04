from __future__ import annotations

import enum
from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from .database import Base


class BookingType(enum.Enum):
    flight = "flight"
    hotel = "hotel"
    vehicle = "vehicle"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    phone = Column(String(40), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    bookings = relationship("Booking", back_populates="user", cascade="all, delete-orphan")


class Flight(Base):
    __tablename__ = "flights"

    id = Column(Integer, primary_key=True)
    origin = Column(String(80), index=True, nullable=False)
    destination = Column(String(80), index=True, nullable=False)
    airline = Column(String(80), nullable=False)
    departure_datetime = Column(DateTime(timezone=True), nullable=False)
    arrival_datetime = Column(DateTime(timezone=True), nullable=False)
    price = Column(Float, nullable=False)
    available_seats = Column(Integer, nullable=False, default=0)


class Hotel(Base):
    __tablename__ = "hotels"

    id = Column(Integer, primary_key=True)
    name = Column(String(120), nullable=False)
    location = Column(String(120), index=True, nullable=False)
    nightly_price = Column(Float, nullable=False)
    star_rating = Column(Integer, nullable=False)
    available_rooms = Column(Integer, nullable=False, default=0)


class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(Integer, primary_key=True)
    company = Column(String(120), nullable=False)
    location = Column(String(120), index=True, nullable=False)
    vehicle_type = Column(String(80), index=True, nullable=False)
    price_per_day = Column(Float, nullable=False)
    available_units = Column(Integer, nullable=False, default=0)


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    booking_type = Column(Enum(BookingType), index=True, nullable=False)
    item_id = Column(Integer, nullable=False)
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    status = Column(String(40), nullable=False, default="active")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    user = relationship("User", back_populates="bookings")
