from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.routers.user_router import user_router
from app.routers.auth_router import auth_router
from app.database import engine, Base
from app.models.user import User
from app.config import GATEWAY_INTERNAL_TOKEN

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Users API")

@app.middleware("http")
async def verify_gateway_token(request: Request, call_next):
    if request.url.path in ["/", "/docs", "/redoc", "/openapi.json"]:
        return await call_next(request)
        
    token = request.headers.get("x-internal-token")
    if token != GATEWAY_INTERNAL_TOKEN:
        return JSONResponse(
            status_code=403, 
            content={"detail": "Forbidden: Invalid or missing internal token"}
        )
        
    return await call_next(request)

app.include_router(user_router)
app.include_router(auth_router)
@app.get("/")
def root():
    return {"message": "API working"}