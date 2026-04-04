from fastapi import FastAPI
from app.routers.user_router import router as user_router


app = FastAPI(title="Users API")
app.include_router(user_router)
def root():
    return {"message": "API working"}