# 工单17 部署说明

## 1. 环境要求

- Python 3.11+ 或当前仓库已验证的 Python 环境
- Windows PowerShell 或兼容 Shell
- Docker Desktop（仅在后续补 Milvus 相关链路时需要）

## 2. 依赖安装

- `python -m pip install -r requirements.txt`

## 3. 运行命令

- `python -m uvicorn 工单17_API并发瓶颈与资源泄漏优化.研发.app:app --host 127.0.0.1 --port 18080`
- `python 工单17_API并发瓶颈与资源泄漏优化/研发/load_test.py --url http://127.0.0.1:18080/ask --requests 20 --concurrency 5`

## 4. Milvus / Docker 依赖

- 当前工单的已验证链路不强依赖 Milvus。
- 如后续补充与 Milvus 相关的脚本联调，可使用：`docker compose -f docker-compose.milvus.yml up -d`。

## 5. 常见问题

- 若命令中引用的输入文件不存在，应先准备真实样本文件再运行。
- 若出现环境依赖缺失，应先按 `requirements.txt` 安装。

## 6. 当前限制

真实 LLM + 真实 Milvus 大规模压测、Locust 大规模压测、长时内存曲线仍待补充。
