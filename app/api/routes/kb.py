import os
import uuid
import shutil
from fastapi import APIRouter, UploadFile, File, Depends, Request, Form
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services import kb_service
from app.core.response import success_response

router = APIRouter(prefix="/kb", tags=["kb"])

UPLOAD_DIR = "data/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload")
async def upload_pdf(
    request: Request,
    file: UploadFile = File(...),
    kb_id: str = Form("default"),
    role_id: int = Form(None),
    db: Session = Depends(get_db)
):
    """上传 PDF 并自动入库"""
    trace_id = getattr(request.state, "trace_id", "")
    
    # 保存上传文件
    file_ext = os.path.splitext(file.filename)[1]
    save_name = f"{uuid.uuid4()}{file_ext}"
    save_path = os.path.join(UPLOAD_DIR, save_name)
    
    with open(save_path, "wb") as f:
        shutil.copyfileobj(file.file, f)
    
    # 执行入库流程
    doc = kb_service.upload_pdf(
        db=db,
        file_path=save_path,
        kb_id=kb_id,
        role_id=role_id
    )
    
    return success_response(
        data={
            "doc_id": doc.id,
            "file_name": doc.file_name,
            "status": doc.status,
            "chunk_count": doc.chunk_count
        },
        message="上传成功，已入库",
        trace_id=trace_id
    )

@router.get("/documents")
async def list_documents(
    request: Request,
    kb_id: str = None,
    db: Session = Depends(get_db)
):
    """获取文档列表"""
    trace_id = getattr(request.state, "trace_id", "")
    docs = kb_service.get_all_documents(db, kb_id=kb_id)
    
    data = [{
        "id": doc.id,
        "kb_id": doc.kb_id,
        "file_name": doc.file_name,
        "status": doc.status,
        "chunk_count": doc.chunk_count,
        "created_at": doc.created_at.isoformat() if doc.created_at else None
    } for doc in docs]
    
    return success_response(data=data, trace_id=trace_id)
@router.get("/list")
async def list_kbs(
    request: Request,
    db: Session = Depends(get_db)
):
    """获取知识库列表"""
    trace_id = getattr(request.state, "trace_id", "")

    docs = kb_service.get_all_documents(db)

    kb_map = {}

    for doc in docs:
        kb_id = doc.kb_id or "default"

        if kb_id not in kb_map:
            kb_map[kb_id] = {
                "kb_id": kb_id,
                "doc_count": 0,
                "chunk_count": 0
            }

        kb_map[kb_id]["doc_count"] += 1
        kb_map[kb_id]["chunk_count"] += doc.chunk_count or 0

    data = list(kb_map.values())

    return success_response(
        data=data,
        trace_id=trace_id
    )
@router.get("/documents/{doc_id}")
async def get_document(
    request: Request,
    doc_id: str,
    db: Session = Depends(get_db)
):
    """获取单个文档详情"""
    trace_id = getattr(request.state, "trace_id", "")
    doc = kb_service.get_document_by_id(db, doc_id)
    
    if not doc:
        return success_response(
            code=404,
            message="文档不存在",
            data=None,
            trace_id=trace_id
        )
    
    return success_response(
        data={
            "id": doc.id,
            "kb_id": doc.kb_id,
            "role_id": doc.role_id,
            "file_name": doc.file_name,
            "status": doc.status,
            "chunk_count": doc.chunk_count,
            "created_at": doc.created_at.isoformat() if doc.created_at else None
        },
        trace_id=trace_id
    )

@router.delete("/documents/{doc_id}")
async def delete_document(
    request: Request,
    doc_id: str,
    db: Session = Depends(get_db)
):
    """删除文档及关联向量"""
    trace_id = getattr(request.state, "trace_id", "")
    
    success = kb_service.delete_document(db, doc_id)
    
    if not success:
        return success_response(
            code=404,
            message="文档不存在",
            data=None,
            trace_id=trace_id
        )
    
    return success_response(
        message="文档已删除，关联向量已清理",
        data=None,
        trace_id=trace_id
    )