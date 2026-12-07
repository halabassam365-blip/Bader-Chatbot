"""FastAPI backend for the Bader coffee-shop chatbot (Groq + gpt-oss-120b)."""
import os
from pathlib import Path
from typing import List, Literal

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from groq import Groq
from pydantic import BaseModel, Field

load_dotenv(Path(__file__).parent.parent / ".env")

MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
MAX_HISTORY = 100  # last N messages sent to the model
SYSTEM_PROMPT = (Path(__file__).parent / "system_prompt.txt").read_text(encoding="utf-8")

api_key = os.getenv("GROQ_API_KEY")
client = Groq(api_key=api_key) if api_key else None

app = FastAPI(title="Bader Chatbot API")


class Message(BaseModel):
    # Only user/assistant roles are accepted from the client, so the
    # system prompt can never be overridden from the UI.
    role: Literal["user", "assistant"]
    content: str = Field(..., max_length=2000)


class ChatRequest(BaseModel):
    messages: List[Message]


class ChatResponse(BaseModel):
    reply: str


@app.get("/health")
def health():
    return {"status": "ok", "model": MODEL, "api_key_loaded": client is not None}


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    if client is None:
        raise HTTPException(status_code=500, detail="GROQ_API_KEY is not set")
    if not req.messages:
        raise HTTPException(status_code=400, detail="messages cannot be empty")

    history = [m.model_dump() for m in req.messages][-MAX_HISTORY:]
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history

    try:
        completion = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0.5,
            max_completion_tokens=1024,
            reasoning_effort="low",
        )
    except Exception as e:  # network / auth / rate-limit errors
        raise HTTPException(status_code=502, detail=f"LLM error: {e}")

    reply = (completion.choices[0].message.content or "").strip()
    return ChatResponse(reply=reply)
