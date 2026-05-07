import json
import logging
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response

from app.api.routes import chat
from app.api.routes import conversations
from app.api.routes import kb
from app.api.routes import prompt
from app.api.routes import roles
from app.api.routes import search


# =========================
# 日志配置
# =========================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


# =========================
# FastAPI 生命周期
# =========================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    FastAPI 推荐的新生命周期写法。

    进入 yield 之前：应用启动时执行
    yield 之后：应用关闭时执行
    """
    logger.info("Application startup")

    yield

    logger.info("Application shutdown")


# =========================
# 创建 FastAPI 应用
# =========================

app = FastAPI(
    title="RAG Roleplay System",
    version="0.1.0",
    lifespan=lifespan
)


# =========================
# CORS 中间件
# =========================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================
# 统一响应中间件
# =========================

@app.middleware("http")
async def unified_response_middleware(request: Request, call_next):
    """
    统一接口响应格式。

    正常 JSON 响应包装成：
    {
      "code": 200,
      "message": "success",
      "data": 原始数据,
      "trace_id": "..."
    }

    如果响应已经是这个格式，就不重复包装。
    """
    trace_id = str(uuid.uuid4())

    try:
        response = await call_next(request)

        # Swagger/OpenAPI 文档相关接口不包装，避免影响 /docs
        if request.url.path in ["/docs", "/redoc", "/openapi.json"]:
            return response

        # 非 JSON 响应不包装
        content_type = response.headers.get("content-type", "")

        if "application/json" not in content_type:
            response.headers["x-trace-id"] = trace_id
            return response

        # 读取原响应 body
        body = b""

        async for chunk in response.body_iterator:
            body += chunk

        if not body:
            wrapped = {
                "code": response.status_code,
                "message": "success" if response.status_code < 400 else "error",
                "data": None,
                "trace_id": trace_id
            }

            return JSONResponse(
                status_code=response.status_code,
                content=wrapped,
                headers={"x-trace-id": trace_id}
            )

        try:
            original_data = json.loads(body.decode("utf-8"))
        except Exception:
            return Response(
                content=body,
                status_code=response.status_code,
                media_type=content_type,
                headers={"x-trace-id": trace_id}
            )

        # 如果已经是统一响应格式，不重复包装
        if (
            isinstance(original_data, dict)
            and "code" in original_data
            and "message" in original_data
            and "data" in original_data
        ):
            original_data.setdefault("trace_id", trace_id)

            return JSONResponse(
                status_code=response.status_code,
                content=original_data,
                headers={"x-trace-id": original_data.get("trace_id", trace_id)}
            )

        wrapped = {
            "code": response.status_code,
            "message": "success" if response.status_code < 400 else "error",
            "data": original_data,
            "trace_id": trace_id
        }

        return JSONResponse(
            status_code=response.status_code,
            content=wrapped,
            headers={"x-trace-id": trace_id}
        )

    except Exception as e:
        logger.exception("Unhandled exception in request")

        return JSONResponse(
            status_code=500,
            content={
                "code": 500,
                "message": "Internal server error",
                "data": None,
                "trace_id": trace_id
            },
            headers={"x-trace-id": trace_id}
        )


# =========================
# 路由注册
# =========================

app.include_router(chat.router)
app.include_router(search.router)
app.include_router(kb.router)
app.include_router(roles.router)
app.include_router(prompt.router)
app.include_router(conversations.router)


# =========================
# 基础检查接口
# =========================

@app.get("/")
def root():
    return {
        "message": "RAG Roleplay System is running"
    }


@app.get("/health")
def health():
    return {
        "status": "ok"
    }