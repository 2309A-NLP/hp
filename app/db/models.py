from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from app.db.base import Base

class Role(Base):
    __tablename__ = "roles"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)
    type = Column(String(20), nullable=False)  # friend, doctor, lawyer
    description = Column(String(200))
    system_prompt_path = Column(String(200))
    kb_id = Column(String(50))  # 绑定的知识库 ID
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Document(Base):
    __tablename__ = "documents"
    
    id = Column(String(36), primary_key=True)  # UUID
    kb_id = Column(String(50), index=True)
    role_id = Column(Integer, ForeignKey("roles.id"))
    file_name = Column(String(200))
    file_path = Column(String(500))
    status = Column(String(20), default="uploading")  # uploading, indexing, completed, failed
    chunk_count = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Conversation(Base):
    __tablename__ = "conversations"
    
    id = Column(String(36), primary_key=True)  # UUID
    user_id = Column(String(50), default="default_user")
    role_id = Column(Integer, ForeignKey("roles.id"))
    title = Column(String(200))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Message(Base):
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(String(36), ForeignKey("conversations.id"))
    role = Column(String(20))  # user / assistant
    content = Column(Text)
    source_json = Column(Text)  # 存储引用的文档片段 JSON
    created_at = Column(DateTime(timezone=True), server_default=func.now())