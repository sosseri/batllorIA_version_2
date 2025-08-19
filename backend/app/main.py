# FastAPI app exposing a /chat endpoint (comments in English)
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Optional
import uuid

from app.core import generate_response

app = FastAPI(title="BatllorIA API")

# CORS: allow local dev & Render
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None

class ChatReply(BaseModel):
    reply: str
    conversation_id: str
    audio_url: Optional[str] = None

# In-memory conversation store (simple; replace with Redis for production)
CONV: Dict[str, List[Dict[str, str]]] = {}

@app.post("/chat", response_model=ChatReply)
def chat(req: ChatRequest):
    if not req.message or not req.message.strip():
        raise HTTPException(status_code=400, detail="Empty message")
    cid = req.conversation_id or str(uuid.uuid4())
    history = CONV.get(cid, [])
    history.append({"role":"user","content":req.message.strip()})
    reply = generate_response(history, topic_hint=req.message)
    history.append({"role":"assistant","content":reply})
    CONV[cid] = history[-20:]  # cap history
    return ChatReply(reply=reply, conversation_id=cid, audio_url=None)

@app.get("/health")
def health():
    return {"status":"ok"}
