# 02_分块策略优化 设计

## 目标

对比不同 chunk_size 和 overlap 参数组合下的分块效果，通过 BM25 检索的 hit_rate 评估最优配置。

## 实验参数

| 维度 | 候选值 |
|------|--------|
| chunk_size | 300, 500, 800, 1000 |
| overlap | 50, 80, 100, 150 |

共 4 组配置（固定 overlap=80，仅变化 chunk_size）进行对比。

## 评估指标

- **total_chunks**：不同 chunk_size 产出的文本块总数，反映存储与索引开销。
- **hit_rate**：10 个测试问题中，BM25 检索能命中相关片段的比例。hit_rate=0 表示检索完全失效。

## 管线流程

```
PDFTextParser → chunk_text(变量size, 变量overlap) → BM25Retriever → 统计 hit_rate
```

## 预期假设

- chunk_size 越小，分块越细，total_chunks 越多，理论上召回粒度更细
- chunk_size 越大，单块包含上下文越多，但可能引入噪声
- hit_rate 受分词质量影响大于 chunk_size 本身
