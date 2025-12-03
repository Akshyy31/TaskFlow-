from pydantic import BaseModel,EmailStr,Field
from typing import Optional


class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str = Field(min_length=6)
    confirm_password: str = Field(min_length=6)

class Login(BaseModel):
    username: str
    password: str


class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    assignee_id: int


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    assignee_id: Optional[int] = None
    feedback: Optional[str] = None
    score: Optional[int] = None


class StatusUpdate(BaseModel):
    status: str
