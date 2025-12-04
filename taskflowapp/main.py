from fastapi import FastAPI
from taskflowapp.database import Base, engine
from taskflowapp.auth import router as auth_router
from taskflowapp.routers import manager, developer

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Taskflow API")

@app.get('/')
def greet():
    return "Welocome to Taskflow Managent"


app.include_router(auth_router)
app.include_router(manager.router)
app.include_router(developer.router)

