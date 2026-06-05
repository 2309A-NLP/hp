#!/usr/bin/env bash
set -euo pipefail

echo "[工单14] 安装依赖"
python -m pip install -r requirements.txt

echo "[工单14] 当前已验证链路不强依赖 Milvus，如后续需要可手动执行："
echo "docker compose -f ../../docker-compose.milvus.yml up -d"

echo "[工单14] 可执行命令"
echo "python 工单14_低质量工业PDF解析修复/研发/industrial_pdf_repair_demo.py --pdf <pdf路径>"
