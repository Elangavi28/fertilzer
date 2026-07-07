from fastapi import APIRouter, Depends, HTTPException,Form
from sqlalchemy.orm import Session
from catlog_service.database.database import get_db
from catlog_service.database.models import Cart
from catlog_service.router.product import Product
from catlog_service.utils.athu import get_current_user
from catlog_service.schema.carts import IncrementQuantity,DecrementQuantity

router = APIRouter(prefix="/cart", tags=["Cart"])

@router.post("/add/{product_id}")
def add_to_cart(
    product_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):

    user_id = current_user["user_id"]
    username = current_user["name"]
    
    # print(current_user)
    
    product = db.query(Product).filter(Product.id == product_id).first()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    if product.remaining_stock <= 0:
        raise HTTPException(status_code=400, detail="Out of stock")

    cart = db.query(Cart).filter(
        Cart.user_id == user_id,
        Cart.product_id == product_id
    ).first()

    if cart:
        cart.quantity += 1
        cart.total_price = cart.quantity * product.price
    else:
        cart = Cart(
            user_id=user_id,
            username=username,
            product_id=product.id,
            product_description=product.description,
            quantity=1,
            total_price=product.price
        )
        db.add(cart)

    # Reduce stock
    product.remaining_stock -= 1

    db.commit()
    db.refresh(cart)

    return {
        "message": "Product added to cart",
        "cart": cart,
    }
    
@router.put("/increment/{product_id}")
def increment_quantity(
    product_id: int,
    request: IncrementQuantity,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):

    user_id = current_user["user_id"]

    cart = db.query(Cart).filter(
        Cart.user_id == user_id,
        Cart.product_id == product_id
    ).first()

    if not cart:
        raise HTTPException(
            status_code=404,
            detail="Product not found in cart"
        )

    product = db.query(Product).filter(
        Product.id == product_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    # Check stock
    if product.remaining_stock < request.quantity:
        raise HTTPException(
            status_code=400,
            detail="Not enough stock available"
        )

    # Increase cart quantity
    cart.quantity += request.quantity

    # Update total price
    cart.total_price = cart.quantity * product.price

    # Reduce remaining stock
    product.remaining_stock -= request.quantity

    db.commit()
    db.refresh(cart)

    return {
        "message": "Quantity increased successfully",
        "cart": cart,
        "remaining_stock": product.remaining_stock
    }
@router.put("/decrement/{product_id}")  
def decrement_quantity(
    product_id: int,
    request: DecrementQuantity,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):

    user_id = current_user["user_id"]

    cart = db.query(Cart).filter(
        Cart.user_id == user_id,
        Cart.product_id == product_id
    ).first()

    if not cart:
        raise HTTPException(
            status_code=404,
            detail="Product not found in cart"
        )

    product = db.query(Product).filter(
        Product.id == product_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    # Cannot remove more than available in cart
    if request.quantity > cart.quantity:
        raise HTTPException(
            status_code=400,
            detail="Invalid quantity"
        )

    # Reduce cart quantity
    cart.quantity -= request.quantity

    # Restore stock
    product.remaining_stock += request.quantity

    # Prevent stock exceeding total stock
    if product.remaining_stock > product.total_stock:
        product.remaining_stock = product.total_stock

    # If quantity becomes 0, remove cart item
    if cart.quantity == 0:
        db.delete(cart)
    else:
        cart.total_price = cart.quantity * product.price

    db.commit()

    return {
        "message": "Quantity decreased successfully",

    }
    
@router.delete("/delete/{product_id}")
def delete_cart_product(
    product_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):

    user_id = current_user["user_id"]

    cart = db.query(Cart).filter(
        Cart.user_id == user_id,
        Cart.product_id == product_id
    ).first()

    if not cart:
        raise HTTPException(
            status_code=404,
            detail="Product not found in cart"
        )

    product = db.query(Product).filter(
        Product.id == product_id
    ).first()

    if product:
        product.remaining_stock += cart.quantity

        if product.remaining_stock > product.total_stock:
            product.remaining_stock = product.total_stock

    db.delete(cart)

    db.commit()

    return {
        "message": "Product removed from cart successfully",
        # "remaining_stock": product.remaining_stock
    }
    

@router.get("/cart")
def get_cart(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):

    user_id = current_user["user_id"]

    cart_items = db.query(Cart).filter(
        Cart.user_id == user_id
    ).all()

    if not cart_items:
        return {
            "message": "Cart is empty",
            "items": [],
            "grand_total": 0
        }

    items = []
    grand_total = 0

    for item in cart_items:

        product = db.query(Product).filter(
            Product.id == item.product_id
        ).first()

        items.append({
            "cart_id": item.id,
            "username": item.username,
            "product_id": item.product_id,
            "product_name": product.name,
            "product_description": product.description,
            "price": product.price,
            "quantity": item.quantity,
            "total_price": item.total_price,
        })

        grand_total += item.total_price

    return {
        "message": "Cart Details",
        "items": items,
        "grand_total": grand_total
    }