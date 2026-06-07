# 06_混合检索优化 设计

## 目标

实现混合检索架构，融合 BM25 关键词检索与向量语义检索，
通过 RRF（Reciprocal Rank Fusion）融合排序，再经 Reranker 精排，
提升检索的召回率和准确率。

## 核心组件

| 组件 | 说明 |
|------|------|
| **BM25Retriever** | 基于 BM25 算法的关键词检索器 |
| **MockLLMClient.embed_texts** | 文本向量化接口（当前为 Mock 实现） |
| **reciprocal_rank_fusion** | RRF 融合算法，合并多路检索结果 |
| **OverlapReranker** | 基于词重叠的重排序器 |

## 技术方案

四阶段检索管线：

1. **BM25 检索** — 对文档分块建立倒排索引，返回 top-K 关键词匹配结果
2. **向量检索** — 将查询和文档块编码为向量，计算余弦相似度，返回 top-K 语义匹配结果
3. **RRF 融合** — 使用 Reciprocal Rank Fusion 公式合并两路结果的排名
4. **Rerank 精排** — 对融合后的候选集进行精细重排序

## 依赖模块

基于 `common/` 共享模块实现文档加载、分块等基础功能。
