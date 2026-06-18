from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from app.config import RESET_PASSWORD_URL, RATE_LIMIT_LOGIN, RATE_LIMIT_PIN_LOGIN, RATE_LIMIT_FORGOT_PASSWORD
from sqlalchemy.orm import Session
from app.database import get_db
from app.limiter import limiter
from app.schemas.auth import TokenResponse, LoginRequest, GoogleAuthURL, RefreshRequest, PinSetupRequest, PinSetupResponse, PinLoginRequest
from app.services.auth_service import login_user, refresh_access_token
from app.services.pin_service import setup_pin, login_with_pin
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.password_reset import ResetPasswordRequest, ForgotPasswordRequest, ForgotPasswordResponse, ResetPasswordResponse
from app.services.password_reset_service import request_password_reset, confirm_password_reset
from app.services.google_auth_service import get_google_auth_url, login_or_register_google_user
from app.services.biometric_service import setup_biometric, login_with_biometric
from app.schemas.auth import BiometricSetupResponse, BiometricLoginRequest


auth_router = APIRouter(prefix="/auth", tags=["Auth"])


@auth_router.post("/login", response_model=TokenResponse)
@limiter.limit(RATE_LIMIT_LOGIN)
def login_user_endpoint(request: Request, login_data: LoginRequest, db: Session = Depends(get_db)):
    return login_user(login_data, db)


@auth_router.post("/refresh")
def refresh_token_endpoint(payload: RefreshRequest, db: Session = Depends(get_db)):
    return refresh_access_token(db, payload.refresh_token)


@auth_router.get("/google", response_model=GoogleAuthURL)
def google_login():
    return {"url": get_google_auth_url()}


@auth_router.get("/google/callback")
def google_callback(code: str, db: Session = Depends(get_db)):
    token_data = login_or_register_google_user(db, code)
    access_token = token_data["access_token"]
    refresh_token = token_data["refresh_token"]
    return RedirectResponse(url=f"bazaar://auth?token={access_token}&refresh_token={refresh_token}")


@auth_router.get("/reset-password/redirect")
def reset_password_redirect(token: str):
    deep_link = f"{RESET_PASSWORD_URL}?token={token}"
    return HTMLResponse(content=f"""
        <html>
            <head><meta http-equiv="refresh" content="0;url={deep_link}"></head>
            <body><script>window.location.href = "{deep_link}";</script></body>
        </html>
    """)


@auth_router.post("/forgot-password", response_model=ForgotPasswordResponse)
@limiter.limit(RATE_LIMIT_FORGOT_PASSWORD)
def forgot_password_endpoint(
    request: Request,
    payload: ForgotPasswordRequest,
    db: Session = Depends(get_db)
):
    return request_password_reset(db, payload.email)


@auth_router.post("/pin/setup", response_model=PinSetupResponse)
def pin_setup_endpoint(
    payload: PinSetupRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return setup_pin(db, current_user.id, payload.pin)


@auth_router.post("/pin/login", response_model=TokenResponse)
@limiter.limit(RATE_LIMIT_PIN_LOGIN)
def pin_login_endpoint(request: Request, payload: PinLoginRequest, db: Session = Depends(get_db)):
    return login_with_pin(db, payload.device_token, payload.pin)


@auth_router.post("/auth/biometric/setup", response_model=BiometricSetupResponse)
def biometric_setup(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return setup_biometric(db, current_user.id)


@auth_router.post("/auth/biometric/login", response_model=TokenResponse)
@limiter.limit(RATE_LIMIT_PIN_LOGIN)
def biometric_login(
    request: Request,
    body: BiometricLoginRequest,
    db: Session = Depends(get_db),
):
    return login_with_biometric(db, body.device_token)


@auth_router.post("/reset-password", response_model=ResetPasswordResponse)
def reset_password_endpoint(
    payload: ResetPasswordRequest,
    db: Session = Depends(get_db)
):
    return confirm_password_reset(
        db=db,
        token=payload.token,
        new_password=payload.new_password,
    )
