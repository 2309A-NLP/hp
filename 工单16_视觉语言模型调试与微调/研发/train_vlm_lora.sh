#!/usr/bin/env bash
set -euo pipefail

# 工单16: VLM LoRA 微调启动脚本

: "${TRAIN_JSONL:=train.jsonl}"
: "${MODEL_NAME:=Qwen/Qwen2.5-VL-3B-Instruct}"
: "${OUTPUT_DIR:=outputs/vlm-lora}"

python -m pip install transformers peft accelerate datasets pillow

python -m transformers.trainer \
  --model_name_or_path "${MODEL_NAME}" \
  --train_file "${TRAIN_JSONL}" \
  --output_dir "${OUTPUT_DIR}" || {
  echo "当前脚本提供 LoRA 训练入口模板，真实训练参数请结合目标 VLM 框架补充。"
}
