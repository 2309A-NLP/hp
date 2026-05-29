# 测试文档

## 1. 测试分类

| 类别 | 文件 | 用例数 | 覆盖范围 |
|------|------|--------|----------|
| 角色隔离 | `tests/test_role_isolation.py` | 11 | 角色配置完整性、kb_id 唯一性、检索不串库、删除知识库 |
| 向量检索 | `tests/test_retrieval.py` | 11 | FAISS 添加/搜索/top_k/空库/元数据、BM25 基本检索、RRF 融合、Reranker、文档切分 |
| API 接口 | `tests/test_chat_api.py` | 15 | 角色列表、聊天（非流式/流式/trace/质量警告）、统计、评测、Pipeline 直接调用 |

**总计：39 个用例，全部通过。**

---

## 2. 测试命令

```bash
# 运行全部测试
pytest tests/ -v

# 运行单个文件
pytest tests/test_role_isolation.py -v

# 运行单个用例
pytest tests/test_chat_api.py::TestChatAPI::test_chat_with_trace -xvs

# 查看覆盖率（需安装 pytest-cov）
pytest tests/ --cov=app --cov-report=term-missing
```

---

## 3. 测试结果

### 3.1 pytest 最新结果

```
============================= test session starts ==============================
platform linux -- Python 3.12.3, pytest-9.0.3
collected 39 items

tests/test_chat_api.py::TestRolesAPI::test_list_roles PASSED             [  2%]
tests/test_chat_api.py::TestChatAPI::test_chat_mentor PASSED             [  5%]
tests/test_chat_api.py::TestChatAPI::test_chat_invalid_role PASSED       [  7%]
tests/test_chat_api.py::TestChatAPI::test_chat_returns_sources PASSED    [ 10%]
tests/test_chat_api.py::TestChatAPI::test_chat_stream PASSED             [ 12%]
tests/test_chat_api.py::TestChatAPI::test_chat_with_trace PASSED         [ 15%]
tests/test_chat_api.py::TestChatAPI::test_chat_quality_warnings PASSED   [ 17%]
tests/test_chat_api.py::TestStatsAPI::test_stats PASSED                  [ 20%]
tests/test_chat_api.py::TestEvalAPI::test_eval_endpoint PASSED           [ 23%]
tests/test_chat_api.py::TestRAGPipeline::test_chat_with_mock_llm PASSED [ 25%]
tests/test_chat_api.py::TestRAGPipeline::test_chat_with_trace PASSED    [ 28%]
tests/test_chat_api.py::TestRAGPipeline::test_chat_rewritten_query PASSED [ 30%]
tests/test_chat_api.py::TestRAGPipeline::test_ingest_and_retrieve PASSED [ 33%]
tests/test_chat_api.py::TestRAGPipeline::test_hybrid_retrieval PASSED   [ 35%]
tests/test_chat_api.py::TestRAGPipeline::test_enhancements_configurable PASSED [ 38%]
tests/test_retrieval.py::TestVectorRetrieval::test_add_and_count PASSED [ 41%]
tests/test_retrieval.py::TestVectorRetrieval::test_search_returns_results PASSED [ 43%]
tests/test_retrieval.py::TestVectorRetrieval::test_search_top_k_limit PASSED [ 46%]
tests/test_retrieval.py::TestVectorRetrieval::test_search_empty_store PASSED [ 48%]
tests/test_retrieval.py::TestVectorRetrieval::test_metadata_preserved PASSED [ 51%]
tests/test_retrieval.py::TestBM25::test_bm25_basic PASSED                [ 53%]
tests/test_retrieval.py::TestBM25::test_bm25_empty PASSED                [ 56%]
tests/test_retrieval.py::TestBM25::test_rrf_fusion PASSED                [ 58%]
tests/test_retrieval.py::TestReranker::test_reranker_basic PASSED        [ 61%]
tests/test_retrieval.py::TestReranker::test_reranker_no_embedder PASSED  [ 64%]
tests/test_retrieval.py::TestDocumentChunking::test_chunk_text_basic PASSED [ 66%]
tests/test_retrieval.py::TestDocumentChunking::test_chunk_text_metadata PASSED [ 69%]
tests/test_retrieval.py::TestDocumentChunking::test_chunk_text_empty PASSED [ 71%]
tests/test_role_isolation.py::TestRoleConfig::test_four_roles_exist PASSED [ 74%]
tests/test_role_isolation.py::TestRoleConfig::test_roles_have_required_fields PASSED [ 76%]
tests/test_role_isolation.py::TestRoleConfig::test_each_role_has_unique_kb_id PASSED [ 79%]
tests/test_role_isolation.py::TestRoleConfig::test_get_role_valid PASSED [ 82%]
tests/test_role_isolation.py::TestRoleConfig::test_get_role_invalid PASSED [ 84%]
tests/test_role_isolation.py::TestRoleConfig::test_list_roles_returns_list PASSED [ 87%]
tests/test_role_isolation.py::TestRoleIsolation::test_mentor_search_only_returns_mentor_docs PASSED [ 89%]
tests/test_role_isolation.py::TestRoleIsolation::test_interview_search_does_not_return_mentor_docs PASSED [ 92%]
tests/test_role_isolation.py::TestRoleIsolation::test_legal_search_only_returns_legal_docs PASSED [ 94%]
tests/test_role_isolation.py::TestRoleIsolation::test_count_per_kb PASSED [ 96%]
tests/test_role_isolation.py::TestRoleIsolation::test_delete_kb PASSED   [100%]

============================== 39 passed in 4.19s ==============================
```

### 3.2 测试覆盖维度

| 维度 | 测试内容 | 验证方式 |
|------|----------|----------|
| 角色配置 | 4 个角色存在、字段完整、kb_id 唯一 | assert 语句 |
| 知识库隔离 | 检索 kb_mentor 不返回 kb_interview 的内容 | 写入不同 kb → 交叉检索验证 |
| 向量检索 | 添加/搜索/top_k 限制/空库/元数据 | FAISS 操作 + 结果断言 |
| BM25 | 基本检索、空索引 | SimpleBM25.search() 结果断言 |
| RRF 融合 | 两个列表融合后排名 | rrf_fusion() 结果验证 doc B 排第一 |
| Reranker | 基本重排序、无 embedder 降级 | rerank_by_similarity() 结果断言 |
| 文档切分 | 基本切分、元数据、空文本 | chunk_text() 结果断言 |
| API 接口 | 角色列表、聊天、流式、trace、统计、评测 | FastAPI TestClient |
| Pipeline | Mock LLM 聊天、trace、query rewrite、混合检索、增强开关 | 直接调用 RAGPipeline |

---

## 4. 测试截图

### RAG 问答效果

![RAG 问答效果](./screenshots/rag-chat.png)

### 日志面板

![日志面板](./screenshots/log-panel.png)

> pytest 终端截图待补充：运行 `pytest tests/ -v` 后截图放入 `测试/screenshots/pytest-result.png`
