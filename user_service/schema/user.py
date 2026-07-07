from pydantic import BaseModel,field_validator
from typing import Optional
import re

class UserCreate(BaseModel):
    id:int
    name: str
    email: str
    phone:str
    password: str
    role: str  # Role can be 'farmer' or 'enduser'
    
    @field_validator("email")
    @classmethod
    def validate_email(cls, value):
        if not value:
            raise ValueError("Email is required")
        return value

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value):
        # Indian mobile number validation
        if not re.fullmatch(r"^[6-9]\d{9}$", value):
            raise ValueError("Phone number must be 10 digits")
        return value
    
class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    phone: str
    role: str

    class Config:
        from_attributes = True
        
class Loginwithemail(BaseModel):
    email: str
    password: str
class Loginwithphone(BaseModel):
    phone: str
    otp: str="123456"
    
class updateUser(BaseModel):
    name:Optional[str] = None
    email:Optional[str] = None
    phone:Optional[str] = None
    role:Optional[str] = None
    
class ForgotPasswordSchema(BaseModel):
    email: str
    new_password: str
    confirm_password: str