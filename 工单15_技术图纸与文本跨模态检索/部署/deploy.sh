#!/usr/bin/env bash
set -euo pipefail

echo "[工单15] 安装依赖"
python -m pip install -r requirements.txt

echo "[工单15] 启动 Milvus"
echo "docker compose -f ../../docker-compose.milvus.yml up -d"

echo "[工单15] 推荐命令"
echo "python 工单15_技术图纸与文本跨模态检索/研发/cross_modal_demo.py --pdf <招股说明书PDF路径> --collection rag_ticket15_cross_modal"
echo "python scripts/run_milvus_validation.py --prospectus1 <招股说明书1.pdf> --prospectus2 <招股说明书2.pdf>"
