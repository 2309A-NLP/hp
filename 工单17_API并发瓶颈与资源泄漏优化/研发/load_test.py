from __future__ import annotations

# 工单17: Python 压测脚本，统计 P95 与内存增长

import argparse
import asyncio
import statistics
import time

import httpx
import psutil


async def worker(client: httpx.AsyncClient, url: str, question: str) -> float:
    start = time.perf_counter()
    response = await client.post(url, json={"question": question})
    response.raise_for_status()
    return time.perf_counter() - start


async def run_load(url: str, requests_count: int, concurrency: int) -> dict:
    process = psutil.Process()
    memory_before = process.memory_info().rss
    semaphore = asyncio.Semaphore(concurrency)
    latencies: list[float] = []

    async with httpx.AsyncClient(timeout=30.0) as client:
        async def guarded(index: int) -> None:
            async with semaphore:
                latency = await worker(client, url, f"ticket17 question {index}")
                latencies.append(latency)

        await asyncio.gather(*(guarded(index) for index in range(requests_count)))

    memory_after = process.memory_info().rss
    p95 = statistics.quantiles(latencies, n=100)[94] if len(latencies) >= 20 else max(latencies, default=0.0)
    return {
        "requests": requests_count,
        "concurrency": concurrency,
        "p95_seconds": round(p95, 4),
        "avg_seconds": round(sum(latencies) / len(latencies), 4) if latencies else 0.0,
        "memory_growth_bytes": memory_after - memory_before,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True)
    parser.add_argument("--requests", type=int, default=50)
    parser.add_argument("--concurrency", type=int, default=10)
    args = parser.parse_args()

    report = asyncio.run(run_load(args.url, args.requests, args.concurrency))
    print(report)


if __name__ == "__main__":
    main()
