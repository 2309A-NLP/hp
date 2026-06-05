from __future__ import annotations

# 工单17: FastAPI 并发接口

from contextlib import asynccontextmanager

from fastapi import FastAPI
from pydantic import BaseModel

from 工单17_API并发瓶颈与资源泄漏优化.研发.service import AsyncRAGService


service = AsyncRAGService()


@asynccontextmanager
async def lifespan(_: FastAPI):
    yield
    await service.close()


app = FastAPI(lifespan=lifespan)


class AskRequest(BaseModel):
    question: str


@app.post("/ask")
async def ask(request: AskRequest) -> dict:
    return await service.ask(request.question)


@app.post("/enqueue")
async def enqueue(request: AskRequest) -> dict:
    return await service.enqueue(request.question)
