# 工单12 研发说明

## 1. 实现内容

- 实现实体抽取、关系抽取、图结构存储、低层实体检索、高层主题检索与增量更新样例。
- 当前实现严格基于仓库中已存在的真实脚本与说明文档，不补写不存在的模块。

## 2. 核心代码路径

- `build_knowledge_graph.py`
- `lightrag_demo.py`
- `incremental_update_demo.py`
- `changed_files.md`
- `core_logic.md`

## 3. 模块职责

- `build_knowledge_graph.py`：见 `工单12_LightRAG优化/研发/build_knowledge_graph.py`。
- `lightrag_demo.py`：见 `工单12_LightRAG优化/研发/lightrag_demo.py`。
- `incremental_update_demo.py`：见 `工单12_LightRAG优化/研发/incremental_update_demo.py`。
- `changed_files.md`：见 `工单12_LightRAG优化/研发/changed_files.md`。
- `core_logic.md`：见 `工单12_LightRAG优化/研发/core_logic.md`。

## 4. 运行方式

- `python 工单12_LightRAG优化/研发/lightrag_demo.py --document tmp/ticket12_sample.txt`
- `python 工单12_LightRAG优化/研发/incremental_update_demo.py --document tmp/ticket12_sample.txt`

## 5. 当前限制

实体归一化、真实复杂问答集对比仍待补充。
