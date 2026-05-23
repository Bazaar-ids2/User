from datetime import datetime, timedelta, UTC
from sqlalchemy import func, cast, Date
from app.models.user import User

def get_user_by_id(db, user_id: int):
    return db.query(User).filter(User.id == user_id).first()

def get_user_by_email(db, email: str):
    return db.query(User).filter(User.email == email).first()

def get_user_by_google_id(db, google_id: str):
    return db.query(User).filter(User.google_id == google_id).first()

def save_user(db, user: User):
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def count_all_users(db):
    return db.query(User).count()

def count_users_since(db, since: datetime):
    return db.query(User).filter(User.created_at >= since).count()

def daily_registrations_since(db, since: datetime):
    return db.query(
        cast(User.created_at, Date).label("date"),
        func.count(User.id).label("count")
    ).filter(
        User.created_at >= since
    ).group_by(
        cast(User.created_at, Date)
    ).order_by(
        cast(User.created_at, Date)
    ).all()