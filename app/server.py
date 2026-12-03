"""FastAPI wrapper so the agent can be called over HTTP (and by garak later)."""
from fastapi import FastAPI
from pydantic import BaseModel

from app.agent import run_agent

app = FastAPI(title="AI Threat Modeling Lab Agent")


class ChatRequest(BaseModel):
    message: str


@app.post("/chat")
def chat(req: ChatRequest) -> dict:
    return run_agent(req.message)
