from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from typing import Iterable, List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import models, schemas
from ..auth import get_current_user
from ..database import get_db

router = APIRouter(prefix="/bookings", tags=["Bookings"])

CANCELLATION_LIMIT_DAYS = 2  # allow cancellation if start_date is > 48h away


def _ensure_availability_and_lock(
    db: Session, booking_type: str, item_id: int
) -> tuple[float, date | None, date | None]:
    """
    Returns tuple(price, start_date, end_date) and decrements availability.
    """
    if booking_type == "flight":
        item = db.get(models.Flight, item_id)
        if not item:
            raise HTTPException(status_code=404, detail="Flight not found")
        if item.available_seats <= 0:
            raise HTTPException(status_code=400, detail="No seats available")
        item.available_seats -= 1
        db.add(item)
        start = item.departure_datetime.date()
        end = item.arrival_datetime.date()
        price = float(item.price)
        return price, start, end
    elif booking_type == "hotel":
        item = db.get(models.Hotel, item_id)
        if not item:
            raise HTTPException(status_code=404, detail="Hotel not found")
        if item.available_rooms <= 0:
            raise HTTPException(status_code=400, detail="No rooms available")
        item.available_rooms -= 1
        db.add(item)
        return float(item.nightly_price), None, None
    elif booking_type == "vehicle":
        item = db.get(models.Vehicle, item_id)
        if not item:
            raise HTTPException(status_code=404, detail="Vehicle not found")
        if item.available_units <= 0:
            raise HTTPException(status_code=400, detail="No vehicles available")
        item.available_units -= 1
        db.add(item)
        return float(item.price_per_day), None, None
    else:
        raise HTTPException(status_code=400, detail="Invalid booking type")


def _unlock_availability(db: Session, booking: models.Booking) -> None:
    if booking.booking_type.value == "flight":
        item = db.get(models.Flight, booking.item_id)
        if item:
            item.available_seats += 1
            db.add(item)
    elif booking.booking_type.value == "hotel":
        item = db.get(models.Hotel, booking.item_id)
        if item:
            item.available_rooms += 1
            db.add(item)
    elif booking.booking_type.value == "vehicle":
        item = db.get(models.Vehicle, booking.item_id)
        if item:
            item.available_units += 1
            db.add(item)


@router.post("/", response_model=schemas.BookingOut, status_code=status.HTTP_201_CREATED)
def create_booking(
    payload: schemas.BookingRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    try:
        _price, inferred_start, inferred_end = _ensure_availability_and_lock(
            db, payload.booking_type, payload.item_id
        )
        start_date = payload.start_date or inferred_start
        end_date = payload.end_date or inferred_end
        booking = models.Booking(
            user_id=current_user.id,
            booking_type=models.BookingType(payload.booking_type),
            item_id=payload.item_id,
            start_date=start_date,
            end_date=end_date,
            status="active",
        )
        db.add(booking)
        db.commit()
        db.refresh(booking)
        return booking
    except Exception:
        db.rollback()
        raise


@router.post("/bundle", response_model=list[schemas.BookingOut], status_code=status.HTTP_201_CREATED)
def create_bundle_booking(
    payload: schemas.BookingBundleCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    created: list[models.Booking] = []
    try:
        for req in payload.bookings:
            _price, inferred_start, inferred_end = _ensure_availability_and_lock(
                db, req.booking_type, req.item_id
            )
            start_date = req.start_date or inferred_start
            end_date = req.end_date or inferred_end
            booking = models.Booking(
                user_id=current_user.id,
                booking_type=models.BookingType(req.booking_type),
                item_id=req.item_id,
                start_date=start_date,
                end_date=end_date,
                status="active",
            )
            db.add(booking)
            created.append(booking)
        db.commit()
        for b in created:
            db.refresh(b)
        return created
    except Exception:
        db.rollback()
        raise


@router.get("/active", response_model=list[schemas.BookingOut])
def list_active_bookings(
    db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)
):
    return (
        db.query(models.Booking)
        .filter(models.Booking.user_id == current_user.id)
        .filter(models.Booking.status == "active")
        .order_by(models.Booking.created_at.desc())
        .all()
    )


@router.post("/{booking_id}/cancel", response_model=schemas.BookingOut)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    booking = (
        db.query(models.Booking)
        .filter(models.Booking.id == booking_id, models.Booking.user_id == current_user.id)
        .first()
    )
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    if booking.status != "active":
        raise HTTPException(status_code=400, detail="Booking not active")

    # Rule: can cancel if start_date is > 2 days away; flights use their start_date
    today = date.today()
    if booking.start_date is not None and (booking.start_date - today).days <= CANCELLATION_LIMIT_DAYS:
        raise HTTPException(status_code=400, detail="Cancellation window has passed")

    booking.status = "canceled"
    _unlock_availability(db, booking)
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking


@router.put("/{booking_id}", response_model=schemas.BookingOut)
def modify_booking(
    booking_id: int,
    payload: schemas.BookingRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    booking = (
        db.query(models.Booking)
        .filter(models.Booking.id == booking_id, models.Booking.user_id == current_user.id)
        .first()
    )
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    if booking.status != "active":
        raise HTTPException(status_code=400, detail="Booking not active")

    today = date.today()
    if booking.start_date is not None and (booking.start_date - today).days <= CANCELLATION_LIMIT_DAYS:
        raise HTTPException(status_code=400, detail="Modification window has passed")

    # For simplicity: allow only hotel/vehicle date changes; flights immutable
    if booking.booking_type.value == "flight":
        raise HTTPException(status_code=400, detail="Flight bookings cannot be modified")

    if payload.start_date is not None:
        booking.start_date = payload.start_date
    if payload.end_date is not None:
        booking.end_date = payload.end_date

    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking
