from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session
import jwt
from app.config import SECRET_KEY, ALGORITHM
from app.database import get_db
from app.repositories.user_repository import get_user_by_id


def require_admin(x_user_id: str = Header(...), db: Session = Depends(get_db)):
    user = get_user_by_id(db, int(x_user_id))
    if user is None or not user.is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    return user

def get_current_user(x_user_id: str = Header(...), db: Session = Depends(get_db)):
    user = get_user_by_id(db, int(x_user_id))
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user