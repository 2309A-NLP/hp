# 优化文档

## 1. 优化背景

PersonaRAG 在基础向量检索之上，逐步增加了多项质量保障和体验优化。所有增强模块均可通过环境变量开关，关闭后退化为简单向量检索。

---

## 2. 优化点总览

| 优化点 | 问题 | 方案 | 涉及模块 | 验证方式 |
|--------|------|------|----------|----------|
| Query Rewrite | 用户问题可能不适合直接向量检索 | LLM 改写查询，使其更适合 embedding 匹配 | `研发/app/query_rewrite.py` | `test_chat_rewritten_query` |
| BM25 + RRF 混合检索 | 纯向量检索对关键词匹配不足 | BM25 关键词检索 + 向量检索 + RRF 融合 | `研发/app/retrieval.py` | `test_hybrid_retrieval`, `test_rrf_fusion` |
| Reranker 重排序 | 检索结果可能不是最优排序 | Embedding 余弦相似度重排序 | `研发/app/reranker.py` | `test_reranker_basic` |
| Quality Gate | 检索结果可能不相关，答案可能无依据 | 检查检索相关性 + 答案 groundedness | `研发/app/quality_gate.py` | `test_chat_quality_warnings` |
| 防幻觉后处理 | LLM 可能生成虚假引用/统计数据 | 正则检测虚假引用、绝对化表述，添加免责声明 | `研发/app/postprocess.py` | 代码审查（正则模式可配置） |
| 流式输出 | 非流式等待时间长 | SSE 流式逐 token 输出 | `研发/app/llm.py`, `研发/app/app.py` | `test_chat_stream` |
| Trace 调试 | 无法观察 RAG 流水线每步执行 | 记录每步输入输出、延迟、警告 | `研发/app/trace.py` | `test_chat_with_trace` |
| 服务器日志 | 无法在前端查看后端日志 | 内存日志缓冲 + `/api/logs` 接口 + 前端日志面板 | `研发/app/log_config.py`, `static/index.html` | 浏览器验证 |
| UTF-8 流式解码 | 流式响应中多字节 UTF-8 字符被截断 | 字节缓冲 + 按行分割，而非按字符解码 | `研发/app/llm.py` | 真实 API 流式测试 |
| Mock 模式 | 单元测试需要真实模型/API | Embedder 和 LLM 均支持 Mock，测试零外部依赖 | `研发/app/embedding.py`, `研发/app/llm.py` | 全部 39 个测试在 Mock 模式下通过 |
| 增强模块可开关 | 不同场景需要不同配置 | 所有增强模块通过环境变量开关 | `研发/app/rag.py`, `研发/.env` | `test_enhancements_configurable` |

---

## 3. 优化详情

### 3.1 Query Rewrite

**问题：** 用户直接输入的问题可能太口语化或太短，不适合向量检索。

**方案：** 用 LLM 改写查询，使其更接近知识库中的文档表述。

**代码：** `研发/app/query_rewrite.py` — `rewrite_query(question, llm, role_context)`

**验证：** `test_chat_rewritten_query` — 验证 `rewritten_query` 字段存在。

---

### 3.2 BM25 + RRF 混合检索

**问题：** 纯向量检索对精确关键词匹配不足（如专业术语、人名、数字）。

**方案：**
1. `SimpleBM25` — 纯 Python BM25 实现，字符级分词
2. `rrf_fusion()` — Reciprocal Rank Fusion 融合向量 + BM25 结果

**代码：** `研发/app/retrieval.py`

**验证：** `test_bm25_basic`, `test_rrf_fusion`, `test_hybrid_retrieval`

---

### 3.3 Reranker 重排序

**问题：** RRF 融合后的结果排序可能不是最优。

**方案：** 用 embedding 余弦相似度对候选结果重排序。

**代码：** `研发/app/reranker.py` — `rerank_by_similarity(query, results, embedder, top_k)`

**验证：** `test_reranker_basic`, `test_reranker_no_embedder`

---

### 3.4 Quality Gate

**问题：** 检索结果可能不相关，LLM 可能基于不相关内容生成看似合理但无依据的回答。

**方案：**
1. `check_retrieval_relevance()` — 检查最高检索分数是否超过阈值
2. `check_answer_groundedness()` — 检查答案关键词在上下文中的覆盖率

**代码：** `研发/app/quality_gate.py`

**验证：** `test_chat_quality_warnings` — 验证质量警告字段存在。

---

### 3.5 防幻觉后处理

**问题：** LLM 可能生成虚假的年份引用、统计数据、权威来源。

**方案：** 正则检测常见幻觉模式，高风险时添加免责声明。

**代码：** `研发/app/postprocess.py` — `detect_hallucination(answer, context)`

**模式：**
- `据…统计…XX%` — 可能的虚假统计数据
- `根据XXXX年的…报告` — 可能的虚假年份引用
- `一定/肯定/绝对` — 过度绝对化表述
- `据世界卫生组织/国家统计局` — 可能的虚假权威来源

---

### 3.6 流式输出

**问题：** 非流式等待 LLM 生成完整回答耗时长，用户体验差。

**方案：** SSE 流式逐 token 输出，前端实时渲染。

**代码：** `研发/app/llm.py` — `chat_stream()`，`研发/app/app.py` — `POST /api/chat/stream`

**修复：** UTF-8 多字节字符截断问题 — 改用字节缓冲 + 按行分割。

---

### 3.7 服务器日志

**问题：** 无法在前端查看后端运行状态。

**方案：**
1. `log_config.py` — 统一日志格式，控制台 + 内存双输出
2. `GET /api/logs` — 返回最近 N 条 JSON 日志
3. 前端日志面板 — 深色终端风格，每 3 秒自动刷新

**代码：** `研发/app/log_config.py`, `研发/app/app.py`, `static/index.html`
