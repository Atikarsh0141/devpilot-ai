
from fastapi import FastAPI


from app.database.connection import Base, engine
from app.database import models

from app.routes.repository_clone import router as repository_clone_router

from app.routes.repository_upload import router as repository_upload_router

from app.routes.chat import router as chat_router
from app.core.config import APP_NAME, APP_VERSION


app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description="Autonomous Software Engineering and Testing Platform"
)

# Create the database tables
Base.metadata.create_all(bind=engine)


@app.get("/")
def home():

    return {
        "message": "Welcome to DevPilot AI!",
        "status": "Backend is running"
    }


@app.get("/health")
def health_check():

    return {
        "status": "healthy"
    }


app.include_router(
    chat_router,
    prefix="/api",
    tags=["AI Chat"]
)


app.include_router(
    repository_upload_router,
    prefix="/api/repositories",
    tags=["Repository Management"]
)

app.include_router(
    repository_clone_router,
    prefix="/api/repositories",
    tags=["Repository Management"]
)