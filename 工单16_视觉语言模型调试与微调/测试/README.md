# 工单16 测试说明

## 1. 测试目标

- 验证 数据转换、LoRA 训练脚本模板、评估脚本。
- 保证测试口径与当前真实运行结果一致，不把 dry-run、Mock LLM 或待补环境写成已完成。

## 2. 测试命令

- `python 工单16_视觉语言模型调试与微调/研发/convert_imdr_to_jsonl.py --input tmp/ticket16.csv --output tmp/ticket16.jsonl`
- `python 工单16_视觉语言模型调试与微调/研发/eval_vlm.py --predictions tmp/vlm_preds.jsonl --labels tmp/vlm_labels.jsonl`

## 3. 测试结果文件

- [`测试结果.md`](./测试结果.md)
- [`测试说明.md`](./测试说明.md)
- [`测试用例.md`](./测试用例.md)

## 4. 截图目录

- [`截图/`](./截图/)
- [`截图说明.md`](./截图说明.md)

## 5. 已完成 / 待补充

- 已完成：已完成脚本与合成评估材料，未执行真实 GPU 微调。
- 当前验证级别：合成样本验证
- 待补充：部分截图或真实环境指标仍未补齐，详见 `截图说明.md`。
