from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional, List, Dict

app = FastAPI(title="Grok Silent API", description="Sيرفر Grok Silent العالمي", version="1.0")

class AskRequest(BaseModel):
    proxy: Optional[str] = None
    message: str
    model: str
    extra_data: Optional[Dict] = None

class AskResponse(BaseModel):
    status: str
    response: str
    stream_response: Optional[List[str]] = None
    images: Optional[List[str]] = None
    extra_data: Optional[Dict] = None

memory_store = {}

@app.post("/ask", response_model=AskResponse)
async def ask(req: AskRequest):
    session_id = req.model
    prev_data = memory_store.get(session_id, {})
    if req.extra_data:
        prev_data.update(req.extra_data)
    memory_store[session_id] = prev_data
    response_text = f"تم تلقي الرسالة: {req.message}"
    return AskResponse(
        status="success",
        response=response_text,
        stream_response=list(response_text),
        images=None,
        extra_data=prev_data
    )
