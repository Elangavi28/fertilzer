from sqlalchemy import Column, Integer, String
from user_service.database.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=True)
    password = Column(String(255), nullable=False)
    phone = Column(String(15), unique=True, nullable=True)
    otp = Column(String(6), nullable=True,default="123456")
    role = Column(String(50), nullable=False)  # Role can be 'farmer' or 'general'