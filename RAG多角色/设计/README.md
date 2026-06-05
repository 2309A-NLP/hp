# 设计文档

## 1. 设计目标

构建一个多角色 RAG 问答系统，核心约束：

1. **知识库隔离**：每个角色绑定独立 `kb_id`，检索时强制按 `kb_id` 过滤，不同角色的知识互不干扰
2. **可扩展**：VectorStore 保留抽象接口，可替换为 Chroma / Milvus
3. **可开关**：所有增强模块（Query Rewrite / BM25 / Reranker / Quality Gate / 防幻觉）可通过环境变量开关
4. **可测试**：Mock 模式支持无真实模型/API 的单元测试

---

## 2. 系统架构图

```mermaid
graph TB
    subgraph 前端
        UI["static/index.html<br/>角色选择 + 聊天 + 日志面板"]
    end

    subgraph 后端 FastAPI
        APP["app/app.py<br/>6 个 API 接口 + 请求日志中间件"]
        CONFIG["app/config.py<br/>4 角色配置"]
        LOG["app/log_config.py<br/>日志系统"]
    end

    subgraph RAG Pipeline
        RAG["app/rag.py<br/>流水线编排"]
        QR["app/query_rewrite.py<br/>LLM 查询改写"]
        EMB["app/embedding.py<br/>BGE / Mock"]
        VS["app/vector_store.py<br/>FAISS + kb_id 过滤"]
        RET["app/retrieval.py<br/>BM25 + RRF"]
        RR["app/reranker.py<br/>Embedding 重排序"]
        QG["app/quality_gate.py<br/>质量门禁"]
        HP["app/postprocess.py<br/>防幻觉后处理"]
        TR["app/trace.py<br/>Trace / Eval"]
    end

    subgraph 外部服务
        LLM["MiMo LLM<br/>OpenAI 兼容 API"]
    end

    UI -->|HTTP/SSE| APP
    APP --> RAG
    APP --> CONFIG
    APP --> LOG
    RAG --> QR --> EMB --> VS
    RAG --> RET
    RET --> RR --> QG --> HP
    RAG --> LLM
    RAG --> TR
```

---

## 3. RAG 流程图

```mermaid
flowchart TD
    START["用户输入问题 + role_id"] --> GET_ROLE["获取角色配置<br/>system_prompt + kb_id"]
    GET_ROLE --> QR_CHECK{"Query Rewrite<br/>开启?"}
    QR_CHECK -->|是| QR["LLM 改写查询"]
    QR_CHECK -->|否| EMB
    QR --> EMB["Embedding 编码"]

    EMB --> VEC["FAISS 向量检索<br/>按 kb_id 过滤"]
    EMB --> BM25["BM25 关键词检索"]
    VEC --> RRF["RRF 融合"]
    BM25 --> RRF

    RRF --> RERANK["Reranker 重排序"]
    RERANK --> CTX["构造上下文"]
    CTX --> PROMPT["构造 Prompt<br/>= 角色 prompt + 上下文 + 问题"]
    PROMPT --> LLM["LLM 生成回答"]
    LLM --> QG{"Quality Gate"}
    QG -->|通过| HP["防幻觉检查"]
    QG -->|警告| HP
    HP --> RETURN["返回 answer + sources + warnings"]
```

---

## 4. 多角色 / 多知识库隔离设计

### 4.1 角色配置

```python
# app/config.py
ROLES = {
    "mentor":          RoleConfig(role_id="mentor",          kb_id="kb_mentor",          system_prompt="...", name="AI 项目导师"),
    "interview_coach": RoleConfig(role_id="interview_coach", kb_id="kb_interview_coach", system_prompt="...", name="面试教练"),
    "legal_advisor":   RoleConfig(role_id="legal_advisor",   kb_id="kb_legal_advisor",   system_prompt="...", name="法律顾问"),
    "companion":       RoleConfig(role_id="companion",       kb_id="kb_companion",       system_prompt="...", name="陪伴助手"),
}
```

### 4.2 向量存储隔离

```python
# app/vector_store.py — FAISS 单 index + 映射表
class FAISSVectorStore:
    _texts: List[str]      # 与 FAISS index 行号对齐
    _kb_ids: List[str]     # 每行对应的 kb_id
    _metadatas: List[dict]

    def search(query_embedding, kb_id, top_k):
        # 1. FAISS 检索 top_k * 10 个候选
        # 2. 按 kb_id 过滤
        # 3. 返回 top_k 个结果
```

### 4.3 隔离验证

```python
# tests/test_role_isolation.py — 11 个测试用例
# 向 kb_mentor 写入"项目管理"内容
# 向 kb_interview 写入"STAR 方法"内容
# 检索 kb_mentor 时不应返回 kb_interview 的内容
# 检索 kb_interview 时不应返回 kb_mentor 的内容
```

---

## 5. 数据流说明

```
用户问题
  ↓
角色配置 (role_id → kb_id + system_prompt)
  ↓
Query Rewrite (LLM 改写，可选)
  ↓
Embedding 编码
  ↓
┌─────────────────┐
│ FAISS 向量检索   │ → 按 kb_id 过滤 → top_k * 3 候选
│ BM25 关键词检索  │ → top_k * 3 候选
└────────┬────────┘
         ↓
    RRF 融合 → top_k * 2 候选
         ↓
    Reranker 重排序 → top_k 结果
         ↓
    构造 Prompt = system_prompt + 检索上下文 + 用户问题
         ↓
    LLM 生成
         ↓
    Quality Gate (检索相关性 + 答案 groundedness)
         ↓
    防幻觉后处理 (正则检测虚假引用)
         ↓
    返回 { answer, sources, quality_warnings, hallucination_flags }
```

---

## 6. 思维导图

```mermaid
mindmap
  root((PersonaRAG))
    设计
      多角色隔离
        kb_id 绑定
        检索过滤
        独立 system prompt
      多知识库隔离
        FAISS 单 index
        映射表过滤
      RAG 检索链路
        Query Rewrite
        BM25 + 向量
        RRF 融合
        Reranker
      质量保障
        Quality Gate
        防幻觉后处理
        Trace 调试
    研发
      Backend FastAPI
      Frontend HTML/JS
      FAISS VectorStore
      BM25 Retriever
      LLM Client
      Embedding Module
    测试
      角色隔离测试
      向量检索测试
      BM25 + RRF 测试
      API 接口测试
      Pipeline 测试
    优化
      Query Rewrite
      Rerank 重排序
      Quality Gate
      流式输出
      防幻觉后处理
    部署
      uvicorn 启动
      .env 配置
      日志系统
```
