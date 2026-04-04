from fastapi import HTTPException
from app.repositories.user_repository import get_user_by_email, save_user
from app.models.user import User

def create_user(db, user_data):
    existing_user = get_user_by_email(db,user_data.email)
    if existing_user:
        raise HTTPException(status_code=400, detail="email already exists")
    
    user = User(name=user_data.name, email= user_data.email)

    return save_user(db, user)

