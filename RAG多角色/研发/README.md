# 研发文档

## 1. 技术栈

| 层级 | 技术 | 说明 |
|------|------|------|
| 后端框架 | FastAPI | 异步 Python Web 框架 |
| 向量库 | FAISS | Facebook 开源向量检索，CPU 版本 |
| Embedding | BAAI/bge-small-zh-v1.5 | 512 维中文 Embedding（可选，支持 Mock） |
| BM25 | 纯 Python 实现 | 字符级分词，无外部依赖 |
| LLM | OpenAI 兼容 API | 支持 MiMo / DeepSeek / OpenAI 等 |
| 前端 | 原生 HTML/CSS/JS | 无框架依赖，单文件 |
| 测试 | pytest | 39 个用例，全部通过 |

---

## 2. 后端模块表

| 模块 | 文件 | 行数 | 职责 |
|------|------|------|------|
| 角色配置 | `app/config.py` | 97 | 4 个角色定义（role_id / name / kb_id / system_prompt） |
| 文档处理 | `app/document.py` | 94 | PDF/TXT/MD 加载 + 固定大小文本切分 |
| Embedding | `app/embedding.py` | 82 | `BaseEmbedder` 抽象 + `BGEEmbedder` + `MockEmbedder` |
| 向量存储 | `app/vector_store.py` | 164 | `VectorStore` 抽象 + `FAISSVectorStore`（单 index + kb_id 映射表） |
| LLM 客户端 | `app/llm.py` | 141 | `LLMClient`（OpenAI 兼容，urllib 实现）+ `MockLLMClient` |
| Query Rewrite | `app/query_rewrite.py` | 34 | LLM 改写查询，使其更适合向量检索 |
| 混合检索 | `app/retrieval.py` | 108 | `SimpleBM25`（字符级分词）+ `rrf_fusion()`（RRF 融合） |
| Reranker | `app/reranker.py` | 61 | `rerank_by_similarity()`，embedding 余弦相似度重排序 |
| 质量门控 | `app/quality_gate.py` | 87 | `check_retrieval_relevance()` + `check_answer_groundedness()` |
| 防幻觉 | `app/postprocess.py` | 81 | `detect_hallucination()`，正则检测虚假引用/统计数据 |
| Trace/Eval | `app/trace.py` | 172 | `RAGTrace`（单次 trace）+ `EvalReport`（批量评测） |
| 日志系统 | `app/log_config.py` | 74 | `setup_logging()` + `MemoryHandler`（内存缓冲供前端读取） |
| RAG 流水线 | `app/rag.py` | 330 | `RAGPipeline`，编排所有模块，支持流式/非流式 |
| API 服务 | `app/app.py` | 245 | FastAPI 后端，6 个 API 接口 + 请求日志中间件 |

---

## 3. 前端模块表

| 模块 | 位置 | 说明 |
|------|------|------|
| 角色选择 | `static/index.html` 左侧栏 | 4 个角色卡片，emoji 图标 + 描述 |
| 聊天区 | `static/index.html` 主区域 | 用户消息气泡 + AI 回复 + 来源展示 |
| 文档上传 | `static/index.html` 左侧栏底部 | 选择文件 + 上传到指定 kb_id |
| 流式输出 | `static/index.html` sendMsg() | SSE 流式接收 token |
| Trace 展示 | `static/index.html` 消息区 | Trace 步骤 + 耗时（可开关） |
| 日志面板 | `static/index.html` 底部 | 深色终端风格，每 3 秒自动刷新 |
| 快捷提问 | `static/index.html` 空状态区 | 每个角色 3 个预置问题 |

---

## 4. RAG 核心链路

```
入口: POST /api/chat 或 POST /api/chat/stream
  ↓
RAGPipeline.chat(question, role_id, top_k, enable_trace)
  ↓
1. get_role(role_id) → RoleConfig(name, kb_id, system_prompt)
2. self.retrieve(query, kb_id, top_k, trace)
   2a. rewrite_query(query, llm)         → 改写后的查询
   2b. self.embedder.encode(query)        → query_embedding
   2c. self.vector_store.search(kb_id)    → vector_results（按 kb_id 过滤）
   2d. self._bm25_indexes[kb_id].search() → bm25_results
   2e. rrf_fusion(vector, bm25)           → fused_results
   2f. rerank_by_similarity(query, fused) → reranked_results
3. self._build_context(results)           → context 文本
4. self._build_messages(role, question, context) → messages
5. self.llm.chat(messages)                → answer
6. run_quality_gates(results, answer, context) → warnings
7. detect_hallucination(answer, context)  → flags
8. return RAGResponse(answer, sources, ...)
```

---

## 5. 源码路径

```
app/
├── __init__.py
├── app.py              # FastAPI 后端
├── config.py           # 角色配置
├── document.py         # 文档加载 + 切分
├── embedding.py        # Embedding 接口
├── llm.py              # LLM 客户端
├── log_config.py       # 日志配置
├── postprocess.py      # 防幻觉后处理
├── quality_gate.py     # 质量门控
├── query_rewrite.py    # Query Rewrite
├── rag.py              # RAG 流水线
├── reranker.py         # Reranker
├── retrieval.py        # BM25 + RRF
├── trace.py            # Trace / Eval
└── vector_store.py     # 向量存储

static/
└── index.html          # 前端（单文件，~830 行）

tests/
├── test_role_isolation.py   # 角色隔离测试（11 tests）
├── test_retrieval.py        # 检索测试（11 tests）
└── test_chat_api.py         # API 测试（15 tests）
```
