from pydantic import BaseModel
from typing import Optional


class UserCreate(BaseModel):
    username: str
    password: str
    role: str

class Login(BaseModel):
    username: str
    password: str


# TASK SCHEMAS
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
