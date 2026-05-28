from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    refresh_token: str


class GoogleAuthURL(BaseModel):
    url: str


class PinSetupRequest(BaseModel):
    device_id: str
    pin: str = Field(..., min_length=6, pattern=r"^\d+$")


class PinLoginRequest(BaseModel):
    device_id: str
    pin: str = Field(..., min_length=6, pattern=r"^\d+$")

