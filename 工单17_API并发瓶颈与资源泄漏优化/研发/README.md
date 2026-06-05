# 工单17 研发说明

## 1. 实现内容

- 实现 FastAPI 并发接口、异步队列、资源释放与小规模压测脚本。
- 当前实现严格基于仓库中已存在的真实脚本与说明文档，不补写不存在的模块。

## 2. 核心代码路径

- `app.py`
- `service.py`
- `load_test.py`
- `locustfile.py`
- `changed_files.md`
- `core_logic.md`

## 3. 模块职责

- `app.py`：见 `工单17_API并发瓶颈与资源泄漏优化/研发/app.py`。
- `service.py`：见 `工单17_API并发瓶颈与资源泄漏优化/研发/service.py`。
- `load_test.py`：见 `工单17_API并发瓶颈与资源泄漏优化/研发/load_test.py`。
- `locustfile.py`：见 `工单17_API并发瓶颈与资源泄漏优化/研发/locustfile.py`。
- `changed_files.md`：见 `工单17_API并发瓶颈与资源泄漏优化/研发/changed_files.md`。
- `core_logic.md`：见 `工单17_API并发瓶颈与资源泄漏优化/研发/core_logic.md`。

## 4. 运行方式

- `python -m uvicorn 工单17_API并发瓶颈与资源泄漏优化.研发.app:app --host 127.0.0.1 --port 18080`
- `python 工单17_API并发瓶颈与资源泄漏优化/研发/load_test.py --url http://127.0.0.1:18080/ask --requests 20 --concurrency 5`

## 5. 当前限制

真实 LLM + 真实 Milvus 大规模压测、Locust 大规模压测、长时内存曲线仍待补充。
