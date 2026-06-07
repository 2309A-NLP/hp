# 工单12 LightRAG演示 - 研发说明

## 脚本清单

| 脚本 | 用途 |
| --- | --- |
| `lightrag_full_demo.py` | 主入口，完整演示 LightRAG 全流程 |
| `lightrag_demo.py` | 基础版演示，展示核心检索逻辑 |
| `build_knowledge_graph.py` | 实体/关系抽取，构建图结构 |
| `incremental_update_demo.py` | 增量更新演示（dry-run 模式） |

## 检索组件

- `LightRAGRetriever`：基于图结构的 LightRAG 检索器。
- `BM25Retriever`：传统关键词检索器，用于对比基线。

## 运行命令

```bash
python 12_LightRAG演示/研发/lightrag_full_demo.py --document <文档路径>
python 12_LightRAG演示/研发/incremental_update_demo.py --document <文档路径>
```

## 当前限制

- 实体抽取基于规则而非 LLM，抽取质量有限。
- 真实业务文档构图与评测待补。
