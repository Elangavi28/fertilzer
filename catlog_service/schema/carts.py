from pydantic import BaseModel


class IncrementQuantity(BaseModel):
    product_id: int
    quantity: int
    
class DecrementQuantity(BaseModel):
    product_id: int
    quantity: int