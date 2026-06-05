# 工单12 测试说明

## 1. 测试目标

- 验证 规则抽取、图结构构建、LightRAG 样例检索、增量更新样例。
- 保证测试口径与当前真实运行结果一致，不把 dry-run、Mock LLM 或待补环境写成已完成。

## 2. 测试命令

- `python 工单12_LightRAG优化/研发/lightrag_demo.py --document tmp/ticket12_sample.txt`
- `python 工单12_LightRAG优化/研发/incremental_update_demo.py --document tmp/ticket12_sample.txt`

## 3. 测试结果文件

- [`测试结果.md`](./测试结果.md)
- [`测试说明.md`](./测试说明.md)
- [`测试用例.md`](./测试用例.md)

## 4. 截图目录

- [`截图/`](./截图/)
- [`截图说明.md`](./截图说明.md)

## 5. 已完成 / 待补充

- 已完成：已完成可运行样例与说明文档，未做真实复杂问答集对比。
- 当前验证级别：合成样本验证
- 待补充：部分截图或真实环境指标仍未补齐，详见 `截图说明.md`。
