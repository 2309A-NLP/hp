#!/usr/bin/env bash
set -euo pipefail

echo "[工单11] 安装依赖"
python -m pip install -r requirements.txt

echo "[工单11] 当前已验证链路不强依赖 Milvus，如后续需要可手动执行："
echo "docker compose -f ../../docker-compose.milvus.yml up -d"

echo "[工单11] 可执行命令"
echo "python 工单11_Embedding模型微调/研发/generate_pairs.py --input <input> --output <pairs.jsonl>"
echo "python 工单11_Embedding模型微调/研发/eval_embedding.py --baseline <baseline.jsonl> --candidate <candidate.jsonl>"
