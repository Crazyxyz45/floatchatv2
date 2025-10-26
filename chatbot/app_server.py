from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from models.final_chat_engine import FinalChatEngine

app = FastAPI(title="FloatChat API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

chat_engine = FinalChatEngine()

class ChatRequest(BaseModel):
    message: str
    context: str | None = None

class ChatResponse(BaseModel):
    text: str

@app.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    resp = chat_engine.process_query(req.message, req.context or "")
    text = resp.get("text", "Sorry, something went wrong.")
    return ChatResponse(text=text)


