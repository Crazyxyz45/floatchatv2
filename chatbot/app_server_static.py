from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from models.final_chat_engine import FinalChatEngine

app = FastAPI(title="FloatChat API + Static")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/", StaticFiles(directory="static", html=True), name="static")

chat_engine = FinalChatEngine()

class ChatRequest(BaseModel):
    message: str
    context: str | None = None

@app.post("/api/chat")
def chat(req: ChatRequest):
    resp = chat_engine.process_query(req.message, req.context or "")
    return {"text": resp.get("text", "Sorry, something went wrong.")}


