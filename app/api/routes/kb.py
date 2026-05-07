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
    trace_id = getattr(request.state, "trace_id", "")

    # =========================
    # 文件类型限制
    # =========================
    if not file.filename.lower().endswith(".pdf"):
        return success_response(
            message="只支持上传 PDF 文件",
            data=None,
            trace_id=trace_id
        )

    # =========================
    # 文件大小限制（5MB）
    # =========================
    content = await file.read()

    if len(content) > 5 * 1024 * 1024:
        return success_response(
            message="文件太大，不能超过 5MB",
            data=None,
            trace_id=trace_id
        )

    # 重置文件指针
    file.file.seek(0)

    # =========================
    # 保存文件
    # =========================
    file_ext = os.path.splitext(file.filename)[1]
    save_name = f"{uuid.uuid4()}{file_ext}"
    save_path = os.path.join(UPLOAD_DIR, save_name)

    with open(save_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    # =========================
    # 入库
    # =========================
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


@router.get("/list")
async def list_kbs(
    request: Request,
    db: Session = Depends(get_db)
):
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

    return success_response(
        data=list(kb_map.values()),
        trace_id=trace_id
    )


@router.get("/documents")
async def list_documents(
    request: Request,
    kb_id: str = None,
    db: Session = Depends(get_db)
):
    trace_id = getattr(request.state, "trace_id", "")

    docs = kb_service.get_all_documents(db, kb_id=kb_id)

    if kb_id and not docs:
        return success_response(
            message=f"知识库 {kb_id} 不存在或没有文档",
            data=[],
            trace_id=trace_id
        )

    if not kb_id and not docs:
        return success_response(
            message="当前没有任何文档",
            data=[],
            trace_id=trace_id
        )

    data = [{
        "id": doc.id,
        "kb_id": doc.kb_id,
        "file_name": doc.file_name,
        "status": doc.status,
        "chunk_count": doc.chunk_count,
        "created_at": doc.created_at.isoformat() if doc.created_at else None
    } for doc in docs]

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
    trace_id = getattr(request.state, "trace_id", "")
    doc = kb_service.get_document_by_id(db, doc_id)

    if not doc:
        return success_response(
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
    trace_id = getattr(request.state, "trace_id", "")

    success = kb_service.delete_document(db, doc_id)

    if not success:
        return success_response(
            message="文档不存在",
            data=None,
            trace_id=trace_id
        )

    return success_response(
        message="文档已删除，关联向量已清理",
        data=None,
        trace_id=trace_id
    )