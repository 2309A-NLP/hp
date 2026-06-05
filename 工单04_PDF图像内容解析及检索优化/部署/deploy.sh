#!/usr/bin/env bash
set -euo pipefail

echo "[工单04] 安装依赖"
python -m pip install -r requirements.txt

echo "[工单04] 启动 Milvus"
echo "docker compose -f ../../docker-compose.milvus.yml up -d"

echo "[工单04] 推荐命令"
echo "python 工单04_PDF图像内容解析及检索优化/研发/image_rag_demo.py --pdf <招股说明书PDF路径> --collection rag_ticket04_images"
echo "python scripts/run_milvus_validation.py --prospectus1 <招股说明书1.pdf> --prospectus2 <招股说明书2.pdf>"
