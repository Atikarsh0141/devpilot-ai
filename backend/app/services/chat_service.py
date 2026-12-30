
from app.llm.ollama_client import generate_response


def process_chat(prompt: str):

    answer = generate_response(prompt)

    return answer
