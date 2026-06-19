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
    pin: str = Field(..., min_length=6, pattern=r"^\d+$")


class PinSetupResponse(BaseModel):
    device_token: str
    message: str


class PinLoginRequest(BaseModel):
    device_token: str
    pin: str = Field(..., min_length=6, pattern=r"^\d+$")

class BiometricSetupResponse(BaseModel):
    device_token: str
    message: str


class BiometricLoginRequest(BaseModel):
    device_token: str

