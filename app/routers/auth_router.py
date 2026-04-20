from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.user import UserCreate, UserResponse
from app.schemas.auth import TokenResponse,LoginRequest
from app.services.auth_service import login_user
from app.schemas.password_reset import ResetPasswordRequest, ForgotPasswordRequest, ForgotPasswordResponse, ResetPasswordResponse
from app.services.password_reset_service import request_password_reset, confirm_password_reset


auth_router = APIRouter(prefix="/auth", tags=["Auth"])

@auth_router.post("/login", response_model=TokenResponse)
def login_user_endpoint(login_data: LoginRequest, db: Session = Depends(get_db)):
    return login_user(login_data, db)


@auth_router.post("/forgot-password", response_model=ForgotPasswordResponse)
def forgot_password_endpoint(
    payload: ForgotPasswordRequest,
    db: Session = Depends(get_db)
):
    return request_password_reset(db, payload.email)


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