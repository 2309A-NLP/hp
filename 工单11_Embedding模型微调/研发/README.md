# 工单11 研发说明

## 1. 实现内容

- 提供样本对生成、三元组构造、训练脚本、评估脚本与 Milvus 重建脚本。
- 当前实现严格基于仓库中已存在的真实脚本与说明文档，不补写不存在的模块。

## 2. 核心代码路径

- `generate_pairs.py`
- `build_triplet_dataset.py`
- `train_embedding.py`
- `eval_embedding.py`
- `milvus_reindex.py`
- `changed_files.md`
- `core_logic.md`

## 3. 模块职责

- `generate_pairs.py`：见 `工单11_Embedding模型微调/研发/generate_pairs.py`。
- `build_triplet_dataset.py`：见 `工单11_Embedding模型微调/研发/build_triplet_dataset.py`。
- `train_embedding.py`：见 `工单11_Embedding模型微调/研发/train_embedding.py`。
- `eval_embedding.py`：见 `工单11_Embedding模型微调/研发/eval_embedding.py`。
- `milvus_reindex.py`：见 `工单11_Embedding模型微调/研发/milvus_reindex.py`。
- `changed_files.md`：见 `工单11_Embedding模型微调/研发/changed_files.md`。
- `core_logic.md`：见 `工单11_Embedding模型微调/研发/core_logic.md`。

## 4. 运行方式

- `python 工单11_Embedding模型微调/研发/generate_pairs.py --input <input> --output <pairs.jsonl>`
- `python 工单11_Embedding模型微调/研发/eval_embedding.py --baseline <baseline.jsonl> --candidate <candidate.jsonl>`

## 5. 当前限制

真实训练、真实 Recall@K/MRR/nDCG 指标、Milvus 重建回归仍待补充。
