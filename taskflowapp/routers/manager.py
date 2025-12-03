from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from taskflowapp.models import Task, User
from taskflowapp.schemas import TaskCreate, TaskUpdate
from taskflowapp.security import get_db, require_role

router = APIRouter(prefix="/manager", tags=["manager"])
manager_only = require_role("manager")


# CREATE A TASK
@router.post("/tasks")
def create_task(
    payload: TaskCreate,
    db: Session = Depends(get_db),
    current_user=Depends(manager_only),
):
    assignee = db.query(User).filter(User.id == payload.assignee_id).first()

    if not assignee:
        raise HTTPException(400, "Assignee not found")

    if assignee.role != "developer":
        raise HTTPException(400, "Assignee must be a developer")

    task = Task(
        title=payload.title,
        description=payload.description,
        assignee_id=payload.assignee_id,
        status="todo",
    )

    db.add(task)
    db.commit()
    db.refresh(task)

    return task


# GET ALL TASKS + FILTERING
@router.get("/tasks")
def get_tasks(
    status: str = None,
    assignee_id: int = None,
    db: Session = Depends(get_db),
    current_user=Depends(manager_only),
):
    query = db.query(Task)

    if status:
        query = query.filter(Task.status == status)
    if assignee_id:
        query = query.filter(Task.assignee_id == assignee_id)

    return query.all()


# UPDATE TASK
@router.patch("/tasks/{task_id}")
def update_task(
    task_id: int,
    payload: TaskUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(manager_only)
):
    task = db.query(Task).filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(404, "Task not found")

    # Apply only fields that were sent in request
    update_data = payload.dict(exclude_unset=True)

    for field, value in update_data.items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)
    return task


# DELETE TASK
@router.delete("/tasks/{task_id}")
def delete_task(
    task_id: int, db: Session = Depends(get_db), current_user=Depends(manager_only)
):
    task = db.query(Task).filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(404, "Task not found")

    db.delete(task)
    db.commit()

    return {"message": "Task deleted"}


@router.get("/developers")
def get_all_developers(
    db: Session = Depends(get_db),
    manager = Depends(require_role("manager"))
):
    developers = db.query(User).filter(User.role == "developer").all()
    return developers