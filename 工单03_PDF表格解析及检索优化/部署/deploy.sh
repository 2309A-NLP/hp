#!/usr/bin/env bash
set -euo pipefail

echo "[工单03] 安装依赖"
python -m pip install -r requirements.txt

echo "[工单03] 启动 Milvus Standalone"
docker compose -f ../../docker-compose.milvus.yml up -d

echo "[工单03] 可执行命令"
echo "docker compose -f docker-compose.milvus.yml up -d"
echo "python scripts/run_milvus_validation.py"
echo "python 工单03_PDF表格解析及检索优化/研发/table_rag_demo.py --pdf <pdf路径> --collection rag_ticket03_tables"
