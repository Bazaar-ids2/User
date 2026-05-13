from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from app.database import get_db
from app.repositories.user_repository import get_user_by_id
from app.models.user import User
from app.dependencies import get_current_user
from app.schemas.user import UserCreate, UserResponse, OwnProfileResponse, PublicUserResponse, UserUpdate
from app.services.user_service import create_user
from app.services.image_service import upload_profile_picture


user_router = APIRouter(prefix="/users", tags=["Users"])

@user_router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user_endpoint(user: UserCreate, db: Session = Depends(get_db)):
    return create_user(db, user)

@user_router.get("/me", response_model=OwnProfileResponse)
def get_own_profile(current_user: User = Depends(get_current_user)):
    return current_user

@user_router.get("/{user_id}", response_model=UserResponse)
def get_user_endpoint(user_id: int, db: Session = Depends(get_db)):
    user = get_user_by_id(db, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user

@user_router.get("/{user_id}/profile", response_model=PublicUserResponse)
def get_public_profile(user_id: int, db: Session = Depends(get_db)):
    user = get_user_by_id(db, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if user.is_blocked:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Este perfil no está disponible.")
    return user


@user_router.patch("/me", response_model=OwnProfileResponse)
def update_profile(data: UserUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if data.name is not None:
        current_user.name = data.name
    if data.description is not None:
        current_user.description = data.description
    db.commit()
    db.refresh(current_user)
    return current_user


@user_router.patch("/me/profile-picture", response_model=OwnProfileResponse)
async def update_profile_picture(file: UploadFile = File(...), current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    contents = await file.read()
    url = upload_profile_picture(contents, file.content_type, current_user.id)
    current_user.profile_picture_url = url
    db.commit()
    db.refresh(current_user)
    return current_user