from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.db.session import get_db
from app.services.chat_service import chat
from app.core.response import success_response

router = APIRouter(prefix="/chat", tags=["chat"])

class ChatRequest(BaseModel):
    session_id: str = "default_session"
    role_id: int
    query: str
    history: str = ""
    top_k: int = 5
    use_rerank: bool = True

@router.post("")
async def chat_endpoint(
    req: ChatRequest,
    request: Request,
    db: Session = Depends(get_db)
):
    trace_id = getattr(request.state, "trace_id", "")
    result = chat(
        db=db,
        session_id=req.session_id,
        role_id=req.role_id,
        query=req.query,
        history=req.history,
        top_k=req.top_k,
        use_rerank=req.use_rerank
    )
    return success_response(data=result, trace_id=trace_id)