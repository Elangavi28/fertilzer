from fastapi import APIRouter, Depends,Form,HTTPException
from sqlalchemy.orm import Session  
from catlog_service.database.database import get_db
from catlog_service.database.models import Product
from catlog_service.utils.athu import get_current_user
from catlog_service.schema.products import ProductCreate
from typing import List

router = APIRouter()

@router.post("/products")
def create_product(
    product: List[ProductCreate],
    db: Session = Depends(get_db)
):
    
    products=[]

    for item in product:
        new_product = Product(
            id=item.id,
            name=item.name,
            description=item.description,
            price=item.price,
            category=item.category,
            total_stock=item.total_stock,
            remaining_stock=item.remaining_stock or item.total_stock
        )
        products.append(new_product)


    db.add_all(products)
    db.commit()

    return {
        "message": "Products created successfully"
    }
    
    
# Get products based on role
@router.get("/products")
def get_products(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    role = current_user["role"]
    if role == "farmer":
        products = db.query(Product).filter(
            Product.category == "farmer"
        ).all()

    elif role == "general":
        products = db.query(Product).filter(
            Product.category == "general"
        ).all()

    else:
        products = []

    return {
        "user_role": role,
        "products": products
    }
    
# @router.post("/update-quantity")
# def update_quantity(product_id: int=Form(...), quantity: int=Form(...), db: Session = Depends(get_db)):

#     product = db.query(Product).filter(
#         Product.id == product_id
#     ).first()

#     if not product:
#         raise HTTPException(
#             status_code=404,
#             detail="Product not found"
#         )

#     if quantity < 1:
#         raise HTTPException(
#             status_code=400,
#             detail="Quantity must be at least 1"
#         )

#     total = product.price * quantity

#     return {
#         "product_id": product.id,
#         "product_name": product.name,
#         "unit_price": product.price,
#         "quantity": quantity,
#         "total_price": total
#     }