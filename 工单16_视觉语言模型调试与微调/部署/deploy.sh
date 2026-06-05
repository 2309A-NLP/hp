#!/usr/bin/env bash
set -euo pipefail

echo "[工单16] 安装依赖"
python -m pip install -r requirements.txt

echo "[工单16] 当前已验证链路不强依赖 Milvus，如后续需要可手动执行："
echo "docker compose -f ../../docker-compose.milvus.yml up -d"

echo "[工单16] 可执行命令"
echo "python 工单16_视觉语言模型调试与微调/研发/convert_imdr_to_jsonl.py --input tmp/ticket16.csv --output tmp/ticket16.jsonl"
echo "python 工单16_视觉语言模型调试与微调/研发/eval_vlm.py --predictions tmp/vlm_preds.jsonl --labels tmp/vlm_labels.jsonl"
