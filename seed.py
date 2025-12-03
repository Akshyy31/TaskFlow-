from taskflowapp.database import Base, engine, SessionLocal
from taskflowapp.models import User
from taskflowapp.security import hash_password

Base.metadata.create_all(bind=engine)
db = SessionLocal()

pm = User(username="pm", password_hash=hash_password("pm123"), role="manager")
db.add(pm)
db.commit()
print("Manager user created: pm / pm123")
