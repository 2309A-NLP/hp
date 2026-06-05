#!/usr/bin/env bash
set -euo pipefail

echo "[工单12] 安装依赖"
python -m pip install -r requirements.txt

echo "[工单12] 当前已验证链路不强依赖 Milvus，如后续需要可手动执行："
echo "docker compose -f ../../docker-compose.milvus.yml up -d"

echo "[工单12] 可执行命令"
echo "python 工单12_LightRAG优化/研发/lightrag_demo.py --document tmp/ticket12_sample.txt"
echo "python 工单12_LightRAG优化/研发/incremental_update_demo.py --document tmp/ticket12_sample.txt"
