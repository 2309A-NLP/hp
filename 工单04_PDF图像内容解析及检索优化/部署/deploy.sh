#!/usr/bin/env bash
set -euo pipefail

echo "[工单04] 安装依赖"
python -m pip install -r requirements.txt

echo "[工单04] 启动 Milvus Standalone"
docker compose -f ../../docker-compose.milvus.yml up -d

echo "[工单04] 可执行命令"
echo "docker compose -f docker-compose.milvus.yml up -d"
echo "python scripts/run_milvus_validation.py"
echo "python 工单04_PDF图像内容解析及检索优化/研发/image_rag_demo.py --pdf <pdf路径> --collection rag_ticket04_images"
