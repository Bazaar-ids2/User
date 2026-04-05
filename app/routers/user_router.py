from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.user import UserCreate, UserResponse
from app.services.user_service import create_user


user_router = APIRouter(prefix="/users", tags=["Users"])

@user_router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user_endpoint(user:UserCreate, db: Session = Depends(get_db)):
    return create_user(db, user)