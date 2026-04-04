from fastapi import FastAPI


app = FastAPI(title="Users API")


def root():
    return {"message": "API working"}