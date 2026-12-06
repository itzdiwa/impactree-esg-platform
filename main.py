
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import requests

app = FastAPI(
    title="Impactree ESG Intelligence Platform",
    description="Autonomous Multi-Agent AI for ESG Reporting",
    version="1.0.0"
)

OLLAMA_URL = "http://localhost:11434"
MODEL_NAME = "llama3.2:3b"


class ChatRequest(BaseModel):
    question: str


@app.get("/")
def home():
    return {
        "message": "Welcome to Impactree ESG Intelligence Platform",
        "status": "running"
    }


@app.get("/health")
def health_check():
    try:
        response = requests.get(
            f"{OLLAMA_URL}/api/tags",
            timeout=10
        )
        response.raise_for_status()

        models = response.json().get("models", [])

        model_available = any(
            model.get("name") == MODEL_NAME
            for model in models
        )

        return {
            "backend": "healthy",
            "ollama": "connected",
            "model": MODEL_NAME,
            "model_available": model_available
        }

    except requests.RequestException as error:
        raise HTTPException(
            status_code=503,
            detail=f"Ollama connection failed: {error}"
        )


@app.post("/api/chat")
def chat(request: ChatRequest):
    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    try:
        response = requests.post(
            f"{OLLAMA_URL}/api/chat",
            json={
                "model": MODEL_NAME,
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "You are an ESG sustainability assistant. "
                            "Answer clearly and accurately. "
                            "Do not invent company data or evidence."
                        )
                    },
                    {
                        "role": "user",
                        "content": request.question
                    }
                ],
                "stream": False
            },
            timeout=180
        )

        response.raise_for_status()
        result = response.json()

        return {
            "question": request.question,
            "answer": result["message"]["content"],
            "model": MODEL_NAME,
            "status": "success"
        }

    except requests.RequestException as error:
        raise HTTPException(
            status_code=503,
            detail=f"LLM request failed: {error}"
        )
