# 工单17 测试说明

## 测试目标

- 验证 FastAPI 服务、并发控制和小规模压测脚本。
- 明确当前为 Mock LLM 小规模压测，不写成真实全链路压测。

## 推荐命令

```powershell
python -m uvicorn 工单17_API并发瓶颈与资源泄漏优化.研发.app:app --host 127.0.0.1 --port 18080
python 工单17_API并发瓶颈与资源泄漏优化/研发/load_test.py --url http://127.0.0.1:18080/ask --requests 20 --concurrency 5
```

## 当前状态

- 真实服务运行：已验证。
- Mock LLM 小规模压测：已验证。
- 真实 LLM / 真实 Milvus 全链路压测：待补。
