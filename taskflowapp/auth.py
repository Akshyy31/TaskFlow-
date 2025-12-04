from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from taskflowapp.schemas import UserCreate, Login
from taskflowapp.security import hash_password, verify_password, create_token, get_db
from taskflowapp.models import User



router = APIRouter(prefix="/auth", tags=["auth"])


# register
@router.post("/register")
def register(payload: UserCreate, db: Session = Depends(get_db)):

    if payload.password != payload.confirm_password:
        raise HTTPException(400, "Passwords do not match")

    if db.query(User).filter(User.username == payload.username).first():
        raise HTTPException(400, "Username already exists")

    if db.query(User).filter(User.email == payload.email).first():
        raise HTTPException(400, "Email already exists")
    
    user = User(
        username=payload.username,
        email=payload.email,
        password_hash=hash_password(payload.password),
        role="developer",   # give the role forcefully
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return {"message": "Developer registered successfully"}


#login
@router.post("/login")
def login(payload: Login, db: Session = Depends(get_db)):

    user = db.query(User).filter(User.username == payload.username).first()
    if not user:
        raise HTTPException(401, "Invalid username or password")

    if not verify_password(payload.password, user.password_hash):
        raise HTTPException(401, "Invalid username or password")

    access_token = create_token({"id": user.id, "role": user.role})
    return {"access_token": access_token}
