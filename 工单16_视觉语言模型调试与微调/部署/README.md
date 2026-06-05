# 工单16 部署说明

## 1. 环境要求

- Python 3.11+ 或当前仓库已验证的 Python 环境
- Windows PowerShell 或兼容 Shell
- Docker Desktop（仅在后续补 Milvus 相关链路时需要）

## 2. 依赖安装

- `python -m pip install -r requirements.txt`

## 3. 运行命令

- `python 工单16_视觉语言模型调试与微调/研发/convert_imdr_to_jsonl.py --input tmp/ticket16.csv --output tmp/ticket16.jsonl`
- `python 工单16_视觉语言模型调试与微调/研发/eval_vlm.py --predictions tmp/vlm_preds.jsonl --labels tmp/vlm_labels.jsonl`

## 4. Milvus / Docker 依赖

- 当前工单的已验证链路不强依赖 Milvus。
- 如后续补充与 Milvus 相关的脚本联调，可使用：`docker compose -f docker-compose.milvus.yml up -d`。

## 5. 常见问题

- 若命令中引用的输入文件不存在，应先准备真实样本文件再运行。
- 若出现环境依赖缺失，应先按 `requirements.txt` 安装。

## 6. 当前限制

GPU LoRA 微调、真实工业术语评估、图纸推理正确性评估仍待补充。
