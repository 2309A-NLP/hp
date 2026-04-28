from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.db.session import get_db
from app.services import conversation_service
from app.core.response import success_response

router = APIRouter(prefix="/conversations", tags=["conversations"])


class CreateRequest(BaseModel):
    user_id: str = "default_user"
    role_id: int
    title: str = "新对话"


@router.post("")
async def create_conversation(
    req: CreateRequest,
    request: Request,
    db: Session = Depends(get_db)
):
    """创建新会话"""
    trace_id = getattr(request.state, "trace_id", "")
    conv = conversation_service.create_conversation(
        db=db,
        user_id=req.user_id,
        role_id=req.role_id,
        title=req.title
    )
    return success_response(
        data={
            "id": conv.id,
            "user_id": conv.user_id,
            "role_id": conv.role_id,
            "title": conv.title,
            "created_at": conv.created_at.isoformat() if conv.created_at else None
        },
        trace_id=trace_id
    )


@router.get("")
async def list_conversations(
    request: Request,
    user_id: str = "default_user",
    db: Session = Depends(get_db)
):
    """获取会话列表"""
    trace_id = getattr(request.state, "trace_id", "")
    convs = conversation_service.get_all_conversations(db, user_id=user_id)
    data = [
        {
            "id": c.id,
            "user_id": c.user_id,
            "role_id": c.role_id,
            "title": c.title,
            "created_at": c.created_at.isoformat() if c.created_at else None
        }
        for c in convs
    ]
    return success_response(data=data, trace_id=trace_id)


@router.get("/{conversation_id}")
async def get_conversation(
    request: Request,
    conversation_id: str,
    db: Session = Depends(get_db)
):
    """获取会话详情及消息"""
    trace_id = getattr(request.state, "trace_id", "")
    conv = conversation_service.get_conversation_by_id(db, conversation_id)
    if not conv:
        return success_response(code=404, message="会话不存在", data=None, trace_id=trace_id)
    
    msgs = conversation_service.get_messages_by_conversation(db, conversation_id)
    msg_data = [
        {
            "role": m.role,
            "content": m.content,
            "source_json": m.source_json,
            "created_at": m.created_at.isoformat() if m.created_at else None
        }
        for m in msgs
    ]
    
    return success_response(
        data={
            "id": conv.id,
            "user_id": conv.user_id,
            "role_id": conv.role_id,
            "title": conv.title,
            "created_at": conv.created_at.isoformat() if conv.created_at else None,
            "messages": msg_data
        },
        trace_id=trace_id
    )