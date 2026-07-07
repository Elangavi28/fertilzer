from sqlalchemy import Column, Integer, String, Float,ForeignKey
from catlog_service.database.database import Base
from sqlalchemy.orm import relationship

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    description = Column(String(255))
    price = Column(Float, nullable=False)
    category = Column(String(255), nullable=False)
    total_stock = Column(Integer, nullable=False)      
    remaining_stock = Column(Integer, nullable=False) 
    
    carts = relationship("Cart", back_populates="product")

class Cart(Base):
    __tablename__ = "cart"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    username = Column(String(255))   
    product_id = Column(Integer, ForeignKey("products.id"))
    product_description = Column(String(255))
    quantity = Column(Integer, default=1)
    total_price = Column(Float)
    
    product = relationship("Product", back_populates="carts")