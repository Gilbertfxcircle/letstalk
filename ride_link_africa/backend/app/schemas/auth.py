from pydantic import BaseModel


class SignupRequest(BaseModel):
    phone: str
    full_name: str
    password: str
    role: str
    vehicle_details: str | None = None


class LoginRequest(BaseModel):
    phone: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    role: str
