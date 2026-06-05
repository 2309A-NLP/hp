# 工单11 测试说明

## 1. 测试目标

- 验证 样本对生成、数据集构建、脚本级评估链路。
- 保证测试口径与当前真实运行结果一致，不把 dry-run、Mock LLM 或待补环境写成已完成。

## 2. 测试命令

- `python 工单11_Embedding模型微调/研发/generate_pairs.py --input <input> --output <pairs.jsonl>`
- `python 工单11_Embedding模型微调/研发/eval_embedding.py --baseline <baseline.jsonl> --candidate <candidate.jsonl>`

## 3. 测试结果文件

- [`测试结果.md`](./测试结果.md)
- [`测试说明.md`](./测试说明.md)
- [`测试用例.md`](./测试用例.md)

## 4. 截图目录

- [`截图/`](./截图/)
- [`截图说明.md`](./截图说明.md)

## 5. 已完成 / 待补充

- 已完成：已完成脚本闭环与合成样本评估材料，尚未执行真实 GPU 训练。
- 当前验证级别：合成样本验证
- 待补充：部分截图或真实环境指标仍未补齐，详见 `截图说明.md`。
