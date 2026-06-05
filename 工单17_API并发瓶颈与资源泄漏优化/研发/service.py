from __future__ import annotations

# 工单17: 并发服务与资源管理

import asyncio
from dataclasses import dataclass, field
from typing import Any

from common.evaluators.latency_profiler import profile_latency
from common.llm_clients.mock_llm import MockLLMClient


@dataclass
class AsyncRAGService:
    concurrency_limit: int = 8
    llm_client: Any = field(default_factory=MockLLMClient)
    latency_bucket: list[float] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.semaphore = asyncio.Semaphore(self.concurrency_limit)
        self.queue: asyncio.Queue[dict[str, Any]] = asyncio.Queue()

    async def ask(self, question: str) -> dict:
        async with self.semaphore:
            with profile_latency(self.latency_bucket):
                await asyncio.sleep(0.01)
                answer = self.llm_client.complete(question)
                return {"question": question, "answer": answer}

    async def enqueue(self, question: str) -> dict:
        payload = {"question": question}
        await self.queue.put(payload)
        return {"queued": self.queue.qsize(), **payload}

    async def close(self) -> None:
        while not self.queue.empty():
            self.queue.get_nowait()
            self.queue.task_done()
