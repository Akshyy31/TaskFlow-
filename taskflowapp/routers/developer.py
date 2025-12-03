from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from taskflowapp.models import Task
from taskflowapp.schemas import StatusUpdate
from taskflowapp.security import get_db, require_role, get_current_user

router = APIRouter(prefix="/developer", tags=["developer"])
developer_only = require_role("developer")


# -----------------------
# GET ONLY MY TASKS
# -----------------------
@router.get("/tasks")
def get_my_tasks(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
    _=Depends(developer_only),  # role check only
):
    tasks = db.query(Task).filter(Task.assignee_id == current_user.id).all()
    return tasks


# UPDATE ONLY TASK STATUS
@router.patch("/tasks/{task_id}")
def update_my_task_status(
    task_id: int,
    payload: StatusUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
    _=Depends(developer_only),  # role check only
):
    task = db.query(Task).filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(404, "Task not found")

    if task.assignee_id != current_user.id:
        raise HTTPException(403, "You do not own this task")

    if payload.status not in ["in-progress", "completed"]:
        raise HTTPException(400, "Invalid status")

    task.status = payload.status
    db.commit()
    db.refresh(task)

    return task
