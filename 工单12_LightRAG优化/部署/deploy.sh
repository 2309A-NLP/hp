#!/usr/bin/env bash
set -euo pipefail

echo "[工单12] 安装依赖"
python -m pip install -r requirements.txt

echo "[工单12] 推荐命令"
echo "python 工单12_LightRAG优化/研发/lightrag_demo.py --document <样例文本路径>"
echo "python 工单12_LightRAG优化/研发/incremental_update_demo.py --document <样例文本路径>"
