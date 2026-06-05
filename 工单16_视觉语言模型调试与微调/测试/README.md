# 工单16 测试说明

## 测试目标

- 验证 IMDR 转 JSONL、LoRA 训练脚本模板、`eval_vlm.py`。
- 保持口径为合成样本验证，不把结果写成真实 GPU 微调结论。

## 推荐命令

```powershell
python 工单16_视觉语言模型调试与微调/研发/convert_imdr_to_jsonl.py --input <input.csv> --output <output.jsonl>
python 工单16_视觉语言模型调试与微调/研发/eval_vlm.py --predictions <preds.jsonl> --labels <labels.jsonl>
```

## 当前状态

- 合成样本验证：已完成。
- 真实 GPU 微调：待补。
