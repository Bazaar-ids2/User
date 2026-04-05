from fastapi import FastAPI
from app.routers.user_router import router as user_router
from app.routers.auth_router import router as auth_router


app = FastAPI(title="Users API")
app.include_router(user_router)
app.include_router(auth_router)
@app.get("/")
def root():
    return {"message": "API working"}