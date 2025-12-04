from fastapi import Depends, HTTPException
from jose import jwt, JWTError, ExpiredSignatureError
from sqlalchemy.orm import Session
from argon2 import PasswordHasher
from datetime import datetime, timedelta
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from taskflowapp.database import SessionLocal
from taskflowapp.models import User

# jwt config
SECRET = "taskflow_secret"
ALGO = "HS256"
TOKEN_EXPIRE_MINUTES = 60

# PASSWORD HASHER
ph = PasswordHasher()

# security schema 
security = HTTPBearer()


# DATABASE DEPENDENCY
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# HASHING / VERIFY
def hash_password(password: str):
    return ph.hash(password)


def verify_password(password: str, hashed: str):
    try:
        ph.verify(hashed, password)
        return True
    except:
        return False

# CREATE TOKEN
def create_token(data: dict):
    data = data.copy()
    data["exp"] = datetime.utcnow() + timedelta(minutes=TOKEN_EXPIRE_MINUTES)
    return jwt.encode(data, SECRET, algorithm=ALGO)


# EXTRACT TOKEN FROM AUTH HEADER
def get_token_header(credentials: HTTPAuthorizationCredentials = Depends(security)):
    if credentials.scheme.lower() != "bearer":
        raise HTTPException(401, "Invalid auth scheme")
    return credentials.credentials

# GET CURRENT USER FROM TOKEN
def get_current_user(
    token: str = Depends(get_token_header),
    db: Session = Depends(get_db)
):
    try:
        payload = jwt.decode(token, SECRET, algorithms=[ALGO])

    except ExpiredSignatureError:
        raise HTTPException(401, "Token expired")

    except JWTError:
        raise HTTPException(401, "Invalid token")

    user_id = payload.get("id")
    if not user_id:
        raise HTTPException(401, "Invalid token payload")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(401, "User not found")

    return user



# ROLE CHECKING
def require_role(role: str):
    def wrapper(current_user = Depends(get_current_user)):
        if current_user.role.lower() != role.lower():
            raise HTTPException(403, "Forbidden")
        return current_user
    return wrapper
