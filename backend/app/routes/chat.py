
import requests

from fastapi import APIRouter, HTTPException

from app.schemas.chat import ChatRequest, ChatResponse
from app.services.chat_service import process_chat
from app.core.config import OLLAMA_MODEL


router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    try:

        answer = process_chat(request.prompt)

        return ChatResponse(
            prompt=request.prompt,
            response=answer,
            model=OLLAMA_MODEL
        )

    except requests.RequestException as error:

        raise HTTPException(
            status_code=503,
            detail=f"Ollama service error: {error}"
        )
