from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.user import UserCreate, UserResponse
from app.schemas.auth import TokenResponse,LoginRequest
from app.services.auth_service import login_user


auth_router = APIRouter(prefix="/auth", tags=["Auth"])

@auth_router.post("/login", response_model=TokenResponse)
def login_user_endpoint(login_data: LoginRequest, db: Session = Depends(get_db)):
    return login_user(login_data, db)