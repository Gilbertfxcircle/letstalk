from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_role
from app.core.security import hash_password, verify_password, create_token
from app.db.session import get_db
from app.models.entities import User, Ride, LocationHistory, JourneyInsight
from app.schemas.auth import SignupRequest, LoginRequest, TokenResponse
from app.schemas.common import MessageResponse
from app.schemas.rides import RideRequest, RideDecision, RideUpdate
from app.services.ai_service import journey_analysis

router = APIRouter()

@router.post("/auth/register", response_model=MessageResponse)
def register(payload: SignupRequest, db: Session = Depends(get_db)):
    if payload.role not in {"rider", "driver"}:
        raise HTTPException(status_code=400, detail="Invalid role")
    if db.scalar(select(User).where(User.phone == payload.phone)):
        raise HTTPException(status_code=400, detail="Phone already exists")
    user = User(
        phone=payload.phone,
        full_name=payload.full_name,
        role=payload.role,
        password_hash=hash_password(payload.password),
        vehicle_details=payload.vehicle_details,
        kyc_status="pending" if payload.role == "driver" else "approved",
    )
    db.add(user)
    db.commit()
    return {"message": "Registered successfully"}

@router.post("/auth/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.phone == payload.phone))
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"access_token": create_token(user.id, user.role), "role": user.role}

@router.post("/rides/request")
def request_ride(payload: RideRequest, rider: User = Depends(require_role("rider")), db: Session = Depends(get_db)):
    fare = 1500 + payload.distance_km * 800
    ride = Ride(rider_id=rider.id, pickup=payload.pickup, destination=payload.destination, distance_km=payload.distance_km, estimated_fare=fare)
    db.add(ride)
    db.add(LocationHistory(user_id=rider.id, place_name=payload.destination))
    db.commit()
    db.refresh(ride)
    return ride

@router.get('/drivers/nearby')
def nearby_drivers(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    drivers = db.scalars(select(User).where(User.role == 'driver', User.is_online == True)).all()
    return [{"id": d.id, "name": d.full_name, "vehicle": d.vehicle_details} for d in drivers]

@router.post('/rides/accept')
def accept_ride(payload: RideDecision, driver: User = Depends(require_role('driver')), db: Session = Depends(get_db)):
    ride = db.get(Ride, payload.ride_id)
    if not ride or ride.status != 'requested':
        raise HTTPException(status_code=404, detail='Ride unavailable')
    ride.driver_id = driver.id
    ride.status = 'accepted'
    db.commit()
    return ride

@router.post('/rides/update')
def update_ride(payload: RideUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ride = db.get(Ride, payload.ride_id)
    if not ride:
        raise HTTPException(status_code=404, detail='Ride not found')
    ride.status = payload.status
    if payload.status == 'completed':
        ride.payment_status = 'paid_simulated'
        insight_data = journey_analysis(ride.distance_km, ride.status)
        db.merge(JourneyInsight(ride_id=ride.id, **insight_data))
    db.commit()
    return ride

@router.get('/ai/journey-analysis/{ride_id}')
def get_journey_analysis(ride_id: int, _: User = Depends(get_current_user), db: Session = Depends(get_db)):
    insight = db.scalar(select(JourneyInsight).where(JourneyInsight.ride_id == ride_id))
    if not insight:
        raise HTTPException(status_code=404, detail='No analysis available yet')
    return insight

@router.get('/locations/history')
def locations_history(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.scalars(select(LocationHistory).where(LocationHistory.user_id == user.id).order_by(LocationHistory.created_at.desc()).limit(10)).all()
    return rows
