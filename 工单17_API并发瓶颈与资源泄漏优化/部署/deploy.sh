#!/usr/bin/env bash
set -euo pipefail

echo "[工单17] 安装依赖"
python -m pip install -r requirements.txt

echo "[工单17] 当前已验证链路不强依赖 Milvus，如后续需要可手动执行："
echo "docker compose -f ../../docker-compose.milvus.yml up -d"

echo "[工单17] 可执行命令"
echo "python -m uvicorn 工单17_API并发瓶颈与资源泄漏优化.研发.app:app --host 127.0.0.1 --port 18080"
echo "python 工单17_API并发瓶颈与资源泄漏优化/研发/load_test.py --url http://127.0.0.1:18080/ask --requests 20 --concurrency 5"
