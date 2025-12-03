from fastapi import Depends, HTTPException, Header
from jose import jwt, JWTError
from sqlalchemy.orm import Session
from argon2 import PasswordHasher
from datetime import datetime, timedelta

from taskflowapp.database import SessionLocal
from taskflowapp.models import User

# -----------------------
# JWT SETTINGS
# -----------------------
SECRET = "taskflow_secret"
ALGO = "HS256"
TOKEN_EXPIRE_MINUTES = 60  # 1 hour


# -----------------------
# PASSWORD HASHER
# -----------------------
ph = PasswordHasher()


# -----------------------
# DATABASE DEPENDENCY
# -----------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# -----------------------
# HASHING / VERIFY
# -----------------------
def hash_password(password: str):
    return ph.hash(password)


def verify_password(password: str, hashed: str):
    try:
        ph.verify(hashed, password)
        return True
    except:
        return False


# -----------------------
# CREATE JWT TOKEN
# -----------------------
def create_token(data: dict):
    data = data.copy()
    data["exp"] = datetime.utcnow() + timedelta(minutes=TOKEN_EXPIRE_MINUTES)
    return jwt.encode(data, SECRET, algorithm=ALGO)


# -----------------------
# TOKEN EXTRACTOR
# -----------------------
def get_token_header(authorization: str = Header(None)):
    if authorization is None:
        raise HTTPException(401, "Authorization header missing")

    if not authorization.startswith("Bearer "):
        raise HTTPException(401, "Invalid token format. Use: Bearer <token>")

    return authorization.split(" ")[1]


# -----------------------
# GET CURRENT USER
# -----------------------
def get_current_user(
    token: str = Depends(get_token_header),
    db: Session = Depends(get_db)
):
    try:
        payload = jwt.decode(token, SECRET, algorithms=[ALGO])
        user_id = payload.get("id")

        if not user_id:
            raise HTTPException(401, "Invalid token payload")

        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(401, "User not found")

        return user

    except JWTError:
        raise HTTPException(401, "Invalid or expired token")


# -----------------------
# ROLE CHECKER
# -----------------------
def require_role(role: str):
    def wrapper(current_user = Depends(get_current_user)):
        if current_user.role.lower() != role.lower():
            raise HTTPException(403, "Forbidden")
        return current_user
    return wrapper
