from fastapi import FastAPI
from catlog_service.database.database import engine,Base
from catlog_service.router import product,cart

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(product.router)
app.include_router(cart.router)

@app.get("/")
def home():
    return {"message": "Product Service Running"}