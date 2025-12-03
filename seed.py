from taskflowapp.database import SessionLocal
from taskflowapp.models import User
from taskflowapp.security import hash_password

db = SessionLocal()

user = User(
    username="project_manager",
    email="projectmanager@gmail.com", 
    password_hash=hash_password("admin123"),
    role="manager"
)

db.add(user)
db.commit()
db.close()

print("Seeded successfully!")
