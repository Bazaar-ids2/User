from datetime import datetime, timedelta, UTC
from fastapi import APIRouter, Depends, Header, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import require_admin
from app.models.user import User
from app.repositories.user_repository import get_user_by_id, count_all_users, count_users_since, daily_registrations_since
from app.schemas.user import UserResponse
from app.services.products_service import block_user_products, unblock_user_products

admin_router = APIRouter(prefix="/admin", tags=["Admin"], dependencies=[Depends(require_admin)])


@admin_router.get("/metrics/users")
def get_user_metrics(days: int = Query(default=30), db: Session = Depends(get_db)):
    since = datetime.now(UTC) - timedelta(days=days)
    total_users = count_all_users(db)
    new_users = count_users_since(db, since)
    daily = daily_registrations_since(db, since)

    return {
        "totalUsers": total_users,
        "newUsersInPeriod": new_users,
        "dailyRegistrations": [
            {"date": str(row.date), "count": row.count} for row in daily
        ]
    }


@admin_router.get("/users", response_model=list[UserResponse])
def list_users(db: Session = Depends(get_db)):
    return db.query(User).all()


@admin_router.patch("/users/{user_id}/promote", response_model=UserResponse)
def promote_user(user_id: int, db: Session = Depends(get_db)):
    user = get_user_by_id(db, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    user.is_admin = True
    db.commit()
    db.refresh(user)
    return user


@admin_router.patch("/users/{user_id}/demote", response_model=UserResponse)
def demote_user(user_id: int, db: Session = Depends(get_db)):
    user = get_user_by_id(db, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    user.is_admin = False
    db.commit()
    db.refresh(user)
    return user


@admin_router.patch("/users/{user_id}/block", response_model=UserResponse)
def block_user(
    user_id: int,
    authorization: str = Header(None),
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    if admin.id == user_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot block yourself")

    user = get_user_by_id(db, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    block_user_products(user_id, authorization)

    user.is_blocked = True
    db.commit()
    db.refresh(user)
    return user


@admin_router.patch("/users/{user_id}/unblock", response_model=UserResponse)
def unblock_user(
    user_id: int,
    authorization: str = Header(None),
    db: Session = Depends(get_db)
):
    user = get_user_by_id(db, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    unblock_user_products(user_id, authorization)

    user.is_blocked = False
    db.commit()
    db.refresh(user)
    return user
