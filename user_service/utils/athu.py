from jose import jwt,JWTError
from datetime import datetime,timedelta
from passlib.context import CryptContext
import os
import dotenv

dotenv.load_dotenv()

KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))
REFRESH_TOKEN_EXPIRE_DAYS = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS"))

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password:str):
    return pwd_context.hash(password)

def verify_password(plain_password,hashed_password):
    return pwd_context.verify(plain_password,hashed_password)

# Create Access Token
def create_token(user):
    payload = {
        "user_id": user["user_id"],
        "name": user["name"], 
        "email": user["email"],
        "phone": user["phone"],
        "role": user["role"],
        "exp": datetime.utcnow() + timedelta(ACCESS_TOKEN_EXPIRE_MINUTES)  # fixed minutes
    }

    token = jwt.encode(
        payload,
        KEY,
        algorithm=ALGORITHM
    )
    return token

# Decode Access Token
def access_token(token: str):
    try:
        payload = jwt.decode(token, KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None

# Create Refresh Token
def refresh_token(user):
    payload = {
        "user_id": user["user_id"],
        "name": user["name"], 
        "email": user["email"],
        "phone": user["phone"],
        "role": user["role"],
        "exp": datetime.utcnow() + timedelta(REFRESH_TOKEN_EXPIRE_DAYS)  # fixed days
    }

    token = jwt.encode(
        payload,
        KEY,
        algorithm=ALGORITHM
    )

    return token
