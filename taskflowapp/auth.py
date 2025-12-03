from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from taskflowapp.schemas import UserCreate, Login
from taskflowapp.security import (
    hash_password, verify_password, create_token, get_db
)
from taskflowapp.models import User

router = APIRouter(prefix="/auth", tags=["auth"])


# -----------------------
# REGISTER
# -----------------------
@router.post("/register")
def register(payload: UserCreate, db: Session = Depends(get_db)):

    # validate role
    role = payload.role.lower()
    if role not in ["developer", "manager"]:
        raise HTTPException(400, "Role must be 'developer' or 'manager'")

    # check username exists
    existing = db.query(User).filter(User.username == payload.username).first()
    if existing:
        raise HTTPException(400, "Username already taken")

    # create user
    user = User(
        username=payload.username,
        password_hash=hash_password(payload.password),
        role=role
    )

    db.add(user)
    db.commit()
    return {"message": f"{role} created successfully"}


# -----------------------
# LOGIN
# -----------------------
@router.post("/login")
def login(payload: Login, db: Session = Depends(get_db)):

    user = db.query(User).filter(User.username == payload.username).first()
    if not user:
        raise HTTPException(401, "Invalid username or password")

    if not verify_password(payload.password, user.password_hash):
        raise HTTPException(401, "Invalid username or password")

    access_token = create_token({"id": user.id, "role": user.role})
    return {"access_token": access_token}
