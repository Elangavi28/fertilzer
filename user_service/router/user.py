from fastapi import APIRouter, Depends,HTTPException,Form
from sqlalchemy.orm import Session
from user_service.database.database import get_db
from user_service.schema.user import ForgotPasswordSchema, UserCreate,Loginwithemail,Loginwithphone,updateUser
from user_service.database.models import User
from user_service.utils.athu import create_token,refresh_token,access_token
import bcrypt
from fastapi.security import HTTPAuthorizationCredentials,HTTPBearer
from fastapi.security.oauth2 import OAuth2PasswordBearer
import random


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")
security = HTTPBearer()
router = APIRouter(prefix="/users")

@router.post("/register")
def register(user: UserCreate=Form(...), db: Session = Depends(get_db)):

    existing_email = db.query(User).filter(
        User.email == user.email
    ).first()

    if existing_email:
        raise HTTPException(
            status_code=400,
            detail="Email already exists"
        )

    existing_phone = db.query(User).filter(
        User.phone == user.phone
    ).first()

    if existing_phone:
        raise HTTPException(
            status_code=400,
            detail="Phone already exists"
        )

    hashed_password = bcrypt.hashpw(
        user.password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

    new_user = User(
        name=user.name,
        email=user.email,
        phone=user.phone,
        password=hashed_password,
        role=user.role
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "message": "User registered successfully"
    }

@router.post("/loginwithemail")
def email_login(
    data: Loginwithemail = Form(...),
    db: Session = Depends(get_db)
):

    user = db.query(User).filter(
        User.email == data.email
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="Email not found"
        )

    is_valid = bcrypt.checkpw(
        data.password.encode("utf-8"),
        user.password.encode("utf-8")
    )

    if not is_valid:
        raise HTTPException(
            status_code=400,
            detail="Invalid password"
        )

    token_data = {
        "user_id": user.id,
        "name": user.name,
        "email": user.email,
        "phone": user.phone,
        "role": user.role
    }

    access = create_token(token_data)
    refresh = refresh_token(token_data)

    return {
        "message": "Email login successful",
        "access_token": access,
        "refresh_token": refresh,
        "role": user.role
    }
    
@router.post("/login/phone")
def phone_login(
    data: Loginwithphone = Form(...),
    db: Session = Depends(get_db)
):

    user = db.query(User).filter(
        User.phone == data.phone
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="Phone not found"
        )

    # Verify default OTP from database
    if user.otp != data.otp:
        raise HTTPException(
            status_code=400,
            detail="Invalid OTP"
        )

    token_data = {
        "user_id": user.id,
        "name": user.name,
        "email": user.email,
        "phone": user.phone,
        "role": user.role
    }

    access = create_token(token_data)
    refresh = refresh_token(token_data)

    return {
        "message": "Phone login successful",
        "access_token": access,
        "refresh_token": refresh,
        "role": user.role
    }

@router.patch("/userupdate/{id}")
def update_user(id: int,data:updateUser=Form(...), credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)):
    
    token = credentials.credentials
    payload = access_token(token)
    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid token"
        )

    user = db.query(User).filter(User.id == id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    update_data = data.dict(exclude_unset=True)
    
    for key, value in update_data.items():
        setattr(user, key, value)
        
    db.commit()
    db.refresh(user)

    return {
        "message": "User updated successfully",
        "data": {
            "name": user.name,
            "email": user.email,
            "phone":user.phone,
            "role":user.role,
        }
    }
    
@router.delete("/userdelete/{id}")
def user_del(id:int,credentials: HTTPAuthorizationCredentials = Depends(security),db:Session=Depends(get_db)):
    
    token = credentials.credentials
    payload = access_token(token)
    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid token"
        )

    user = db.query(User).filter(User.id == id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    db.delete(user)
    db.commit()
    return{
        "message": "User deleted successfully"
    }
    
    
@router.post("/forgot-password")
def forgot_password(data: ForgotPasswordSchema, db: Session = Depends(get_db)):

    # Check email exists
    user = db.query(User).filter(User.email == data.email).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="Email not found"
        )

    # Check password match
    if data.new_password != data.confirm_password:
        raise HTTPException(
            status_code=400,
            detail="Passwords do not match"
        )

    # Hash new password
    hashed_password = bcrypt.hashpw(
        data.new_password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

    # Update password
    user.password = hashed_password
    db.commit()

    return {
        "message": "Password updated successfully"
    }