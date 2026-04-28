from fastapi import FastAPI, Request
from pymilvus import connections, utility
import logging
from app.core.config import settings
from app.core.logger import setup_logging, TraceIDMiddleware
from app.core.exceptions import global_exception_handler
from app.core.response import success_response

setup_logging()
logger = logging.getLogger(__name__)

# 1. 先创建 app
app = FastAPI(title="RAG Roleplay System", version="0.1.0")

# 2. 添加中间件
app.add_middleware(TraceIDMiddleware)
app.add_exception_handler(Exception, global_exception_handler)

# 3. 导入路由
from app.api.routes import roles
from app.api.routes import prompt
from app.api.routes import search
from app.api.routes import chat
from app.api.routes import kb
from app.api.routes import conversations

# 4. 注册路由（必须在 app 创建之后）
app.include_router(roles.router)
app.include_router(prompt.router)
app.include_router(search.router)
app.include_router(chat.router)
app.include_router(kb.router)
app.include_router(conversations.router)


@app.on_event("startup")
async def startup_event():
    logger.info("Application startup")


@app.get("/health")
async def health_check(request: Request):
    trace_id = getattr(request.state, "trace_id", "")
    return success_response(data={"status": "healthy"}, trace_id=trace_id)


@app.get("/milvus/ping")
async def milvus_ping(request: Request):
    trace_id = getattr(request.state, "trace_id", "")
    try:
        connections.connect(
            alias="default",
            host=settings.MILVUS_HOST,
            port=settings.MILVUS_PORT,
            timeout=5
        )
        version = utility.get_server_version()
        return success_response(
            data={
                "status": "connected",
                "host": settings.MILVUS_HOST,
                "port": settings.MILVUS_PORT,
                "server_version": version
            },
            trace_id=trace_id
        )
    except Exception as e:
        logger.error(f"Milvus connection failed: {e}")
        return success_response(
            data={
                "status": "disconnected",
                "host": settings.MILVUS_HOST,
                "port": settings.MILVUS_PORT,
                "error": str(e)
            },
            trace_id=trace_id
        )