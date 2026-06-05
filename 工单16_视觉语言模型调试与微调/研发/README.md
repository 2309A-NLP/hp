# 工单16 研发说明

## 1. 实现内容

- 提供 IMDR 转 JSONL、LoRA 配置脚本、评估脚本与前后对比模板。
- 当前实现严格基于仓库中已存在的真实脚本与说明文档，不补写不存在的模块。

## 2. 核心代码路径

- `convert_imdr_to_jsonl.py`
- `train_vlm_lora.sh`
- `eval_vlm.py`
- `changed_files.md`
- `core_logic.md`

## 3. 模块职责

- `convert_imdr_to_jsonl.py`：见 `工单16_视觉语言模型调试与微调/研发/convert_imdr_to_jsonl.py`。
- `train_vlm_lora.sh`：见 `工单16_视觉语言模型调试与微调/研发/train_vlm_lora.sh`。
- `eval_vlm.py`：见 `工单16_视觉语言模型调试与微调/研发/eval_vlm.py`。
- `changed_files.md`：见 `工单16_视觉语言模型调试与微调/研发/changed_files.md`。
- `core_logic.md`：见 `工单16_视觉语言模型调试与微调/研发/core_logic.md`。

## 4. 运行方式

- `python 工单16_视觉语言模型调试与微调/研发/convert_imdr_to_jsonl.py --input tmp/ticket16.csv --output tmp/ticket16.jsonl`
- `python 工单16_视觉语言模型调试与微调/研发/eval_vlm.py --predictions tmp/vlm_preds.jsonl --labels tmp/vlm_labels.jsonl`

## 5. 当前限制

GPU LoRA 微调、真实工业术语评估、图纸推理正确性评估仍待补充。
