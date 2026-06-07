# 工单12 LightRAG演示 - 部署说明

## 环境要求

- Python 3.11+
- 依赖包：见 `requirements.txt`

## 运行命令

```bash
# 完整演示（推荐）
python 12_LightRAG演示/研发/lightrag_full_demo.py --document "招股说明书1.pdf"

# 基础版演示
python 12_LightRAG演示/研发/lightrag_demo.py --document "招股说明书1.pdf"

# 增量更新演示
python 12_LightRAG演示/研发/incremental_update_demo.py --document "招股说明书1.pdf"
```

## 当前说明

- 本部署仅用于思路演示和样例验证。
- 不包含生产级知识图谱构建、实体归一化、图数据库等能力。
