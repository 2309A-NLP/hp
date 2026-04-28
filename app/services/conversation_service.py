import uuid
from datetime import datetime
from sqlalchemy.orm import Session
from app.db.models import Conversation, Message


def create_conversation(db: Session, user_id: str, role_id: int, title: str = "新对话") -> Conversation:
    """创建新会话"""
    conv = Conversation(
        id=str(uuid.uuid4()),
        user_id=user_id,
        role_id=role_id,
        title=title,
        created_at=datetime.now()
    )
    db.add(conv)
    db.commit()
    db.refresh(conv)
    return conv


def save_message(db: Session, conversation_id: str, role: str, content: str, source_json: str = None):
    """保存一条消息到数据库"""
    msg = Message(
        conversation_id=conversation_id,
        role=role,
        content=content,
        source_json=source_json,
        created_at=datetime.now()
    )
    db.add(msg)
    db.commit()
    return msg


def get_all_conversations(db: Session, user_id: str = "default_user") -> list:
    """获取用户的所有会话列表"""
    return db.query(Conversation).filter(
        Conversation.user_id == user_id
    ).order_by(Conversation.created_at.desc()).all()


def get_conversation_by_id(db: Session, conversation_id: str) -> Conversation:
    """获取单个会话详情"""
    return db.query(Conversation).filter(Conversation.id == conversation_id).first()


def get_messages_by_conversation(db: Session, conversation_id: str) -> list:
    """获取某个会话的所有消息"""
    return db.query(Message).filter(
        Message.conversation_id == conversation_id
    ).order_by(Message.created_at.asc()).all()