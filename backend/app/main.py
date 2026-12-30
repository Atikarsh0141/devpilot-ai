
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import requests

from app.llm import generate_response

app = FastAPI(
    title="DevPilot AI",
    description="Autonomous Software Engineering and Testing Platform",
    version="1.0.0"
)


class ChatRequest(BaseModel):
    prompt: str


@app.get("/")
def home():
    return {
        "message": "Welcome to DevPilot AI!",
        "status": "Backend is running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/api/chat")
def chat(request: ChatRequest):

    try:
        answer = generate_response(request.prompt)

        return {
            "prompt": request.prompt,
            "response": answer,
            "model": "qwen2.5-coder:1.5b"
        }

    except requests.RequestException as error:
        raise HTTPException(
            status_code=503,
            detail=f"Could not connect to Ollama: {error}"
        )
