from fastapi import FastAPI
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from prometheus_fastapi_instrumentator import Instrumentator
from app.limiter import limiter
from app.routers.user_router import user_router
from app.routers.auth_router import auth_router
from app.routers.admin_router import admin_router
from app.routers.health_router import health_router
from app.database import engine, Base
from app.models.user import User
from app.models.refresh_token import RefreshToken
from app.models.device_pin import DevicePin

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Users API")
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.include_router(user_router)
app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(health_router)

Instrumentator().instrument(app).expose(app)

@app.get("/")
def root():
    return {"message": "API working"}
