"""
FastAPI 后端（完整版）
提供角色列表、文档上传、聊天（含 trace）、评测报告、日志接口。
"""

import os
import json
import time
import tempfile
import logging
from typing import List, Optional

# 加载 .env 文件（从项目根目录）
from dotenv import load_dotenv
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(_PROJECT_ROOT, ".env"))

from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Request
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

from .config import list_roles, get_role, ROLES
from .rag import RAGPipeline
from .llm import LLMClient, MockLLMClient
from .embedding import get_embedder
from .vector_store import FAISSVectorStore
from .trace import run_eval
from .log_config import setup_logging, get_recent_logs

# ── 日志初始化 ──────────────────────────────────────────

logger = setup_logging(os.environ.get("LOG_LEVEL", "INFO"))

# ── 初始化 ──────────────────────────────────────────────

USE_MOCK_EMBEDDER = os.environ.get("USE_MOCK_EMBEDDER", "true").lower() == "true"
USE_MOCK_LLM = os.environ.get("USE_MOCK_LLM", "false").lower() == "true"

logger.info("初始化 PersonaRAG 系统...")
logger.info(f"  Embedder: {'Mock' if USE_MOCK_EMBEDDER else 'BGE'}")
logger.info(f"  LLM:      {'Mock' if USE_MOCK_LLM else 'Real'}")

embedder = get_embedder(use_mock=USE_MOCK_EMBEDDER)
vector_store = FAISSVectorStore(dim=embedder.dimension)

if USE_MOCK_LLM:
    llm = MockLLMClient()
else:
    llm = LLMClient()
    logger.info(f"  LLM URL:  {llm.base_url}")
    logger.info(f"  LLM Model: {llm.model}")

pipeline = RAGPipeline(
    embedder=embedder,
    vector_store=vector_store,
    llm=llm,
    use_mock_embedder=False,
    use_query_rewrite=os.environ.get("USE_QUERY_REWRITE", "true").lower() == "true",
    use_hybrid=os.environ.get("USE_HYBRID", "true").lower() == "true",
    use_reranker=os.environ.get("USE_RERANKER", "true").lower() == "true",
    use_quality_gate=os.environ.get("USE_QUALITY_GATE", "true").lower() == "true",
    use_postprocess=os.environ.get("USE_POSTPROCESS", "true").lower() == "true",
)
logger.info("PersonaRAG 初始化完成 ✓")

app = FastAPI(
    title="PersonaRAG — 多角色 RAG 问答系统",
    description="支持 4 个角色，含 Query Rewrite / BM25+RRF / Reranker / Quality Gate / 防幻觉后处理",
    version="2.0.0",
)

# ── 请求日志中间件 ──────────────────────────────────────

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration = (time.time() - start) * 1000
    # 只记录 API 请求，不记录静态资源
    if request.url.path.startswith("/api/"):
        logger.info(
            f"{request.method} {request.url.path} → {response.status_code} ({duration:.0f}ms)"
        )
    return response


# 静态文件
STATIC_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")
if os.path.isdir(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


# ── 请求模型 ──────────────────────────────────────────────

class ChatRequest(BaseModel):
    question: str
    role_id: str
    top_k: int = 5
    enable_trace: bool = False


class EvalRequest(BaseModel):
    test_cases: List[dict]


# ── 接口 ──────────────────────────────────────────────────

@app.get("/")
async def index():
    html_path = os.path.join(STATIC_DIR, "index.html")
    if os.path.exists(html_path):
        return FileResponse(html_path)
    return {"message": "PersonaRAG API is running. Visit /docs for API docs."}


@app.get("/api/roles")
async def api_roles():
    return {"roles": list_roles()}


@app.post("/api/chat")
async def api_chat(req: ChatRequest):
    """非流式聊天，支持 trace"""
    logger.info(f"[Chat] role={req.role_id} q={req.question[:60]}")
    try:
        result = pipeline.chat(
            question=req.question,
            role_id=req.role_id,
            top_k=req.top_k,
            enable_trace=req.enable_trace,
        )
        resp = {
            "answer": result.answer,
            "sources": result.sources,
            "role_id": result.role_id,
            "role_name": result.role_name,
        }
        if result.rewritten_query:
            resp["rewritten_query"] = result.rewritten_query
        if result.quality_warnings:
            resp["quality_warnings"] = result.quality_warnings
        if result.hallucination_flags:
            resp["hallucination_flags"] = result.hallucination_flags
        if result.trace:
            resp["trace"] = result.trace
        logger.info(
            f"[Chat] 完成: answer={len(result.answer)}字, sources={len(result.sources)}, "
            f"质量警告={len(result.quality_warnings)}, 幻觉标记={len(result.hallucination_flags)}"
        )
        return resp
    except ValueError as e:
        logger.warning(f"[Chat] 参数错误: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"[Chat] 异常: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/chat/stream")
async def api_chat_stream(req: ChatRequest):
    """流式聊天（SSE）"""
    logger.info(f"[Stream] role={req.role_id} q={req.question[:60]}")

    def generate():
        token_count = 0
        try:
            for token in pipeline.chat_stream(
                question=req.question,
                role_id=req.role_id,
                top_k=req.top_k,
            ):
                token_count += 1
                yield f"data: {json.dumps({'token': token}, ensure_ascii=False)}\n\n"
            yield "data: [DONE]\n\n"
            logger.info(f"[Stream] 完成: {token_count} tokens")
        except Exception as e:
            logger.error(f"[Stream] 异常: {e}", exc_info=True)
            yield f"data: {json.dumps({'error': str(e)}, ensure_ascii=False)}\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")


@app.post("/api/upload")
async def api_upload(
    file: UploadFile = File(...),
    kb_id: str = Form(...),
):
    if not file.filename:
        raise HTTPException(400, "未选择文件")

    suffix = os.path.splitext(file.filename)[1].lower()
    if suffix not in (".pdf", ".txt", ".md"):
        raise HTTPException(400, f"不支持的文件格式: {suffix}，仅支持 .pdf .txt .md")

    logger.info(f"[Upload] file={file.filename} → {kb_id}")

    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        count = pipeline.ingest_document(tmp_path, kb_id=kb_id)
        logger.info(f"[Upload] 完成: {file.filename} → {count} chunks → {kb_id}")
        return {
            "message": f"上传成功，已切分为 {count} 个文档块",
            "filename": file.filename,
            "kb_id": kb_id,
            "chunks": count,
        }
    except Exception as e:
        logger.error(f"[Upload] 失败: {e}", exc_info=True)
        raise HTTPException(500, f"文档处理失败: {e}")
    finally:
        os.unlink(tmp_path)


@app.get("/api/stats")
async def api_stats():
    return {"stats": pipeline.get_stats()}


@app.get("/api/logs")
async def api_logs(n: int = 50):
    """返回最近 n 条日志"""
    return {"logs": get_recent_logs(n)}


@app.post("/api/eval")
async def api_eval(req: EvalRequest):
    """批量评测接口"""
    if not req.test_cases:
        raise HTTPException(400, "test_cases 不能为空")
    logger.info(f"[Eval] 开始评测: {len(req.test_cases)} 条用例")
    report = run_eval(pipeline, req.test_cases)
    logger.info(
        f"[Eval] 完成: 成功={report.successful}, 失败={report.failed}, "
        f"质量通过率={report.quality_pass_rate:.1%}"
    )
    return {
        "report": report.to_dict(),
        "markdown": report.to_markdown(),
    }
