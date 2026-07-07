from pydantic import BaseModel

class ProductCreate(BaseModel):
    id: int
    name: str
    description: str
    price: float
    category: str   
    total_stock: int
    remaining_stock: int | None = None
    
