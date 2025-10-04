from __future__ import annotations

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from .database import Base, engine, SessionLocal
from .routers import auth as auth_router
from .routers import users as users_router
from .routers import search as search_router
from .routers import bookings as bookings_router
from .seed import seed_data

app = FastAPI(title="Sistema de Reservas de Viagens", version="0.1.0")

# CORS for local dev tools
origins = [
    os.getenv("CORS_ORIGIN", "http://localhost:5173"),
    "http://localhost:3000",
    "http://127.0.0.1:5173",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    # Create tables
    Base.metadata.create_all(bind=engine)
    # Seed initial data if needed
    db: Session = SessionLocal()
    try:
        seed_data(db)
    finally:
        db.close()


app.include_router(auth_router.router)
app.include_router(users_router.router)
app.include_router(search_router.router)
app.include_router(bookings_router.router)


@app.get("/")
def root():
    return {"status": "ok", "service": "Travel Booking API"}
