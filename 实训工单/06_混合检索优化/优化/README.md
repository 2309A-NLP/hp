# 06_混合检索优化 优化

## 当前局限性

### 1. BM25 中文分词质量不足

当前使用基础分词方案，对专业术语（如"招股说明书"、"武汉兴图新科"）切分不准确，
导致 BM25 检索全部返回 0 分。
优化方向：
- 接入 jieba 自定义词典，添加领域专有名词
- 尝试 pkuseg、HanLP 等更精确的中文分词工具

### 2. 向量模型为 Mock 实现

`MockLLMClient.embed_texts` 返回随机向量，无法产生有意义的语义相似度。
优化方向：替换为真实 embedding 模型（如 text2vec-base-chinese、BGE、M3E 等）。

### 3. Reranker 过于简单

当前 OverlapReranker 仅基于词重叠比例计算分数，本质上与 BM25 面临相同的分词问题。
优化方向：
- 接入 Cross-Encoder 重排序模型（如 bge-reranker-base）
- 使用 LLM-based Reranker 进行语义级精排

### 4. 缺少向量数据库

当前向量检索在内存中暴力计算，无法扩展到大规模文档集。
优化方向：接入 FAISS、Milvus 或 Chroma 等向量数据库。
