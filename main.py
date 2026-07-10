from fastapi import FastAPI
from pydantic import BaseModel

from ai import generate_tutor_response

app = FastAPI()

class ChatRequest(BaseModel):
    message: str
    history: list = []

@app.get("/")
def root():
    return {"status": "running"}

@app.post("/chat")
def chat(data: ChatRequest):

    history = "\n".join(data.history)

    answer = generate_tutor_response(
        data.message,
        history
    )

    return {
        "response": answer
    }