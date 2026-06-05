# 工单17 优化说明

| 优化点 | 问题 | 方案 | 涉及模块 | 验证方式 |
| --- | --- | --- | --- | --- |
| 并发控制 | 请求并发下资源竞争 | 使用 semaphore 限流与异步队列 | `工单17_API并发瓶颈与资源泄漏优化/研发/service.py` | load_test.py |
| 压测证据 | 无量化结果难说明优化 | 保留 requests/concurrency/p95/memory_growth 统计 | `工单17_API并发瓶颈与资源泄漏优化/研发/load_test.py` | 测试/测试结果.md |
