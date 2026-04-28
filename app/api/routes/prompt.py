from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.db.session import get_db
from app.services.prompt_builder import build_prompt
from app.core.response import success_response

router = APIRouter(prefix="/prompt", tags=["prompt"])   # <--- 这一行必须有！

class PreviewRequest(BaseModel):
    role_id: int
    query: str

@router.post("/preview")
async def preview_prompt(
    req: PreviewRequest,
    request: Request,
    db: Session = Depends(get_db)
):
    trace_id = getattr(request.state, "trace_id", "")
    
    prompt = build_prompt(
        db=db,
        role_id=req.role_id,
        query=req.query,
        history="",
        context=""
    )
    
    return success_response(
        data={
            "role_id": req.role_id,
            "query": req.query,
            "prompt": prompt
        },
        trace_id=trace_id
    )