from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/search", tags=["Search"])


@router.get("/flights", response_model=list[schemas.FlightOut])
def search_flights(
    origin: str = Query(..., description="City or airport of origin"),
    destination: str = Query(..., description="City or airport of destination"),
    departure_date: date = Query(..., description="Departure date (YYYY-MM-DD)"),
    db: Session = Depends(get_db),
):
    q = (
        db.query(models.Flight)
        .filter(models.Flight.origin.ilike(f"%{origin}%"))
        .filter(models.Flight.destination.ilike(f"%{destination}%"))
    )
    # Match same calendar date
    results = [
        f
        for f in q.all()
        if f.departure_datetime.date() == departure_date
    ]
    return results


@router.get("/hotels", response_model=list[schemas.HotelOut])
def search_hotels(
    location: str = Query(..., description="City or region"),
    check_in: date = Query(...),
    check_out: date = Query(...),
    guests: int = Query(1, ge=1),
    db: Session = Depends(get_db),
):
    # For demo purposes, we only filter by location; availability not computed
    hotels = db.query(models.Hotel).filter(models.Hotel.location.ilike(f"%{location}%")).all()
    return hotels


@router.get("/vehicles", response_model=list[schemas.VehicleOut])
def search_vehicles(
    location: str = Query(..., description="Pickup location"),
    pickup_date: date = Query(...),
    vehicle_type: str | None = Query(None),
    db: Session = Depends(get_db),
):
    q = db.query(models.Vehicle).filter(models.Vehicle.location.ilike(f"%{location}%"))
    if vehicle_type:
        q = q.filter(models.Vehicle.vehicle_type.ilike(f"%{vehicle_type}%"))
    return q.all()
