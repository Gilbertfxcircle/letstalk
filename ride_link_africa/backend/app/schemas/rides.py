from pydantic import BaseModel


class RideRequest(BaseModel):
    pickup: str
    destination: str
    distance_km: float


class RideDecision(BaseModel):
    ride_id: int


class RideUpdate(BaseModel):
    ride_id: int
    status: str
