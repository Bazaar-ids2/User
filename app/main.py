from fastapi import FastAPI
from app.routers.user_router import user_router
from app.routers.auth_router import auth_router
from app.routers.admin_router import admin_router
from app.database import engine, Base
from app.models.user import User
from app.models.refresh_token import RefreshToken

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Users API")
app.include_router(user_router)
app.include_router(auth_router)
app.include_router(admin_router)
@app.get("/")
def root():
    return {"message": "API working"}