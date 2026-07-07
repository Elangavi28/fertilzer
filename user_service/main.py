from fastapi import FastAPI
from user_service.database.database import engine,Base
from user_service.router import user

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(user.router)

@app.get("/")
def home():
    return {"message": "User Service Running"}