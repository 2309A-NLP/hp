import os
import uuid
import json
from datetime import datetime
from sqlalchemy.orm import Session
from app.db.models import Document
from app.rag.pdf_parser import parse_pdf, save_parsed_result
from app.rag.text_cleaner import clean_pages
from app.rag.chunker import chunk_text, save_chunks
from app.rag.embedder import embedder
from app.rag.milvus_store import insert_to_milvus, delete_from_milvus

UPLOAD_DIR = "data/uploads"

def upload_pdf(db: Session, file_path: str, kb_id: str, role_id: int = None):
    """
    上传 PDF 并执行完整入库流程：
    解析 → 清洗 → 分块 → 向量化 → 入库 Milvus → 写数据库记录
    """
    # 1. 解析 PDF
    pages = parse_pdf(file_path)
    
    # 2. 清洗
    cleaned_pages = clean_pages(pages)
    
    # 3. 分块
    chunks = chunk_text(cleaned_pages, method="paragraph")
    
    # 4. 向量化
    texts = [c["text"][:2000] for c in chunks]
    vectors = embedder.encode(texts)
    
    # 5. 给每张卡片打上 kb_id 标签
    for i, chunk in enumerate(chunks):
        chunk["kb_id"] = kb_id
        chunk["role_id"] = role_id
    
    # 6. 存入 Milvus
    doc_id = str(uuid.uuid4())
    insert_to_milvus(chunks, vectors, doc_id)
    
    # 7. 写数据库记录
    file_name = os.path.basename(file_path)
    doc = Document(
        id=doc_id,
        kb_id=kb_id,
        role_id=role_id,
        file_name=file_name,
        file_path=file_path,
        status="completed",
        chunk_count=len(chunks),
        created_at=datetime.now()
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    
    # 8. 保存 chunk 到本地（可选，方便调试）
    os.makedirs("data/processed", exist_ok=True)
    chunks_path = f"data/processed/{file_name}_chunks.json"
    save_chunks(chunks, chunks_path)
    
    return doc

def get_all_documents(db: Session, kb_id: str = None):
    """获取文档列表，可按知识库过滤"""
    query = db.query(Document)
    if kb_id:
        query = query.filter(Document.kb_id == kb_id)
    return query.order_by(Document.created_at.desc()).all()

def get_document_by_id(db: Session, doc_id: str):
    """获取单个文档详情"""
    return db.query(Document).filter(Document.id == doc_id).first()

def delete_document(db: Session, doc_id: str):
    """删除文档：清理 Milvus 向量 + 删除数据库记录 + 删除本地文件"""
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        return False
    
    # 1. 从 Milvus 删除向量
    delete_from_milvus(doc_id)
    
    # 2. 删除本地上传的文件
    if os.path.exists(doc.file_path):
        os.remove(doc.file_path)
    
    # 3. 删除数据库记录
    db.delete(doc)
    db.commit()
    return True