# 06_混合检索优化 研发

## 核心脚本

`hybrid_retrieval_demo.py` — 混合检索演示程序。

## 输出内容

脚本依次输出四个阶段的检索结果：

1. **bm25_top3** — BM25 关键词检索的前 3 个结果及其分数
2. **vector_top3** — 向量语义检索的前 3 个结果及其分数
3. **fused_top3** — RRF 融合后的前 3 个结果及其融合分数
4. **reranked_top3** — Reranker 精排后的前 3 个结果及其重排分数

## 组件实现

- **BM25Retriever**：使用 rank_bm25 库，对文档块建立 BM25 索引
- **MockLLMClient.embed_texts**：模拟向量化接口，返回随机向量（生产环境需替换为真实 embedding 模型）
- **reciprocal_rank_fusion**：标准 RRF 公式 `1/(k+rank)` 融合多路排名
- **OverlapReranker**：计算查询与文档的词重叠比例作为重排分数

## 技术栈

- 使用 Mock LLM 进行文本向量化
- BM25 进行关键词检索
- 运行命令：`python 06_混合检索优化/研发/hybrid_retrieval_demo.py --pdf "招股说明书1.pdf"`
