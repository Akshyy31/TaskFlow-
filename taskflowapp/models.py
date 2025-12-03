from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from taskflowapp.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, nullable=False)
    email = Column(String, unique=True, nullable=False, index=True)   # ← ADD THIS
    password_hash = Column(String, nullable=False)
    role = Column(String, nullable=False)

class Task(Base):
    __tablename__ = "tasks"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(String, nullable=True)
    status = Column(String, default="todo")
    feedback = Column(String, nullable=True)
    score = Column(Integer, nullable=True)
     
    assignee_id = Column(Integer, ForeignKey("users.id"), nullable=False)