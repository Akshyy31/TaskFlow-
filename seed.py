from taskflowapp.database import SessionLocal
from taskflowapp.models import User
from taskflowapp.security import hash_password

db = SessionLocal()

pm = User(
    username="project_manager",
    password_hash=hash_password("manager@123"),
    role="manager"
)

db.add(pm)
db.commit()
db.close()

print("project manager user created")
