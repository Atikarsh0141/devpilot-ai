
import requests

from app.core.config import (
    OLLAMA_BASE_URL,
    OLLAMA_MODEL
)


def generate_response(prompt: str):

    url = f"{OLLAMA_BASE_URL}/api/generate"

    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False
    }

    response = requests.post(
        url,
        json=payload,
        timeout=180
    )

    response.raise_for_status()

    result = response.json()

    return result["response"]
