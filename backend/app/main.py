
from fastapi import FastAPI

from app.routes.chat import router as chat_router
from app.core.config import APP_NAME, APP_VERSION


app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description="Autonomous Software Engineering and Testing Platform"
)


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
