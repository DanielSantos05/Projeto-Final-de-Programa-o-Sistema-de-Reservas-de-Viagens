from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from . import models


def seed_data(db: Session) -> None:
    if db.query(models.Flight).count() == 0:
        base = datetime.now(timezone.utc).replace(hour=8, minute=0, second=0, microsecond=0)
        flights = [
            models.Flight(
                origin="Lisboa",
                destination="Porto",
                airline="TAP",
                departure_datetime=base + timedelta(days=3),
                arrival_datetime=base + timedelta(days=3, hours=1),
                price=49.99,
                available_seats=50,
            ),
            models.Flight(
                origin="Lisboa",
                destination="Madrid",
                airline="Iberia",
                departure_datetime=base + timedelta(days=5, hours=2),
                arrival_datetime=base + timedelta(days=5, hours=4),
                price=79.99,
                available_seats=30,
            ),
            models.Flight(
                origin="Porto",
                destination="Paris",
                airline="Air France",
                departure_datetime=base + timedelta(days=7, hours=1),
                arrival_datetime=base + timedelta(days=7, hours=3),
                price=129.9,
                available_seats=25,
            ),
        ]
        db.add_all(flights)
        db.commit()

    if db.query(models.Hotel).count() == 0:
        hotels = [
            models.Hotel(name="Hotel Centro", location="Lisboa", nightly_price=89.0, star_rating=3, available_rooms=10),
            models.Hotel(name="Ribeira Stay", location="Porto", nightly_price=110.0, star_rating=4, available_rooms=8),
            models.Hotel(name="Costa Sol Resort", location="Algarve", nightly_price=150.0, star_rating=5, available_rooms=5),
        ]
        db.add_all(hotels)
        db.commit()

    if db.query(models.Vehicle).count() == 0:
        vehicles = [
            models.Vehicle(company="DriveNow", location="Lisboa", vehicle_type="Económico", price_per_day=25.0, available_units=12),
            models.Vehicle(company="AutoRent", location="Porto", vehicle_type="SUV", price_per_day=55.0, available_units=6),
            models.Vehicle(company="Wheels4U", location="Lisboa", vehicle_type="Compacto", price_per_day=30.0, available_units=10),
        ]
        db.add_all(vehicles)
        db.commit()
