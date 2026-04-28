from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services import role_service
from app.core.response import success_response

router = APIRouter(prefix="/roles", tags=["roles"])

@router.get("")
async def get_roles(request: Request, db: Session = Depends(get_db)):
    trace_id = getattr(request.state, "trace_id", "")
    roles = role_service.get_all_roles(db)
    data = []
    for r in roles:
        data.append({
        "id": r.id,
        "name": r.name,
        "type": r.type,
        "description": r.description,
        "kb_id": r.kb_id,
        "created_at": r.created_at.isoformat() if r.created_at else None
    })
    return success_response(data=data, trace_id=trace_id)