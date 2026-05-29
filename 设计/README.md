# 设计材料

## 项目设计目标

PersonaRAG 的设计目标是把多角色对话和 RAG 知识库问答结合起来，让不同角色只访问自己绑定的知识库，并在回答时返回引用来源和调试链路。

当前设计重点：

- 多角色隔离：通过 `role_id` 查询角色，通过 `kb_id` 限制检索范围。
- 多知识库隔离：有 `kb_id` 的角色只查自己的知识库。
- RAG 检索链路：关键词兜底 + Milvus 向量召回 + 相关性过滤 + 可选 rerank。
- 可追溯回答：返回 `answer`、`references` 和 `debug_trace`。
- 异常安全：Redis 写入失败不阻断主链路；无有效上下文时跳过 LLM。

待补充设计：

- Query Rewrite 独立模块。
- 流式问答接口。
- 独立前端交互设计。
- Nginx / MySQL / 生产部署拓扑。
- OCR / VLM 文档解析增强。

## 系统架构图

```mermaid
flowchart LR
    U[用户] --> FE[前端 UI<br/>待补充]
    FE --> API[FastAPI API]
    API --> CHAT[chat_service]
    CHAT --> ROLE[role_service<br/>读取角色和 kb_id]
    CHAT --> MEM[Redis Memory<br/>短期消息写入]
    CHAT --> RET[retriever]
    RET --> KW[关键词兜底]
    RET --> EMB[Embedding<br/>当前本地占位实现]
    EMB --> MILVUS[(Milvus rag_chunks)]
    RET --> FILTER[相关性过滤]
    FILTER --> RERANK[rerank<br/>轻量余弦重排]
    RERANK --> GATE[质量门控<br/>无上下文跳过 LLM]
    GATE --> PROMPT[prompt_builder]
    PROMPT --> LLM[llm_service]
    LLM --> RESP[answer + references + debug_trace]
    RESP --> API
    API --> FE

    CHAT --> DB[(SQLite<br/>角色/文档/会话元数据)]
    MILVUS --> MINIO[(MinIO<br/>Milvus 依赖)]
    MILVUS --> ETCD[(etcd)]
    NGINX[Nginx 待补充] -.-> API
    MYSQL[(MySQL 待补充<br/>当前 SQLite)] -.-> DB
```

## RAG 流程图

```mermaid
flowchart TD
    Q[用户问题 query] --> R[角色识别 role_id]
    R --> K[获取 role.kb_id]
    K --> Scope{是否有 kb_id}
    Scope -->|有| RoleKB[只查角色知识库]
    Scope -->|无| GlobalKB[查 global 范围]
    RoleKB --> Rewrite[Query Rewrite 待补充]
    GlobalKB --> Rewrite
    Rewrite --> Recall[关键词兜底 + 向量召回]
    Recall --> Milvus[(Milvus)]
    Milvus --> Filter[过滤明显无关资料]
    Filter --> Rerank{use_rerank}
    Rerank -->|是| Sort[rerank_score 排序]
    Rerank -->|否| TopK[截取 top_k]
    Sort --> TopK
    TopK --> Gate{final_context_count > 0}
    Gate -->|否| Skip[跳过 LLM，返回 no_relevant_context]
    Gate -->|是| Prompt[Prompt 拼接]
    Prompt --> LLM[LLM 生成]
    LLM --> Ref[整理 references]
    Ref --> Out[返回 answer + references + debug_trace]
```

## 多角色 / 多知识库隔离设计

| 设计点 | 当前实现 | 真实路径 |
|---|---|---|
| 角色模型 | `Role` 包含 `id`、`name`、`type`、`description`、`kb_id` | `app/db/models.py` |
| 角色查询 | 根据 `role_id` 从数据库读取角色 | `app/services/role_service.py` |
| 检索范围 | 有 `kb_id` 时传入 retriever，只查角色库 | `app/services/chat_service.py` |
| Milvus 过滤 | 通过表达式 `kb_id == "...“` 限定范围 | `app/rag/retriever.py` |
| 不自动串库 | 有 `kb_id` 的角色不 fallback 到 global | `app/services/chat_service.py` |

## 数据流说明

### 文档入库数据流

```text
PDF 上传
  ↓
PyMuPDF 解析页面
  ↓
文本清洗
  ↓
段落分块 chunk
  ↓
embedding
  ↓
写入 Milvus：text / file_name / page_num / kb_id / doc_id / vector
  ↓
SQLite Document 表记录元数据
```

### 问答数据流

```text
用户 query + role_id
  ↓
查询角色和 kb_id
  ↓
按 kb_id 检索 Milvus
  ↓
过滤 / rerank
  ↓
final_cards 进入 prompt
  ↓
LLM 生成 answer
  ↓
final_cards 整理成 references
  ↓
debug_trace 输出链路状态
```

## 思维导图

```mermaid
mindmap
  root((RAG 角色知识库系统))
    设计
      多角色隔离
      多知识库隔离
      RAG 检索链路
      短期记忆
      长期记忆待补充
    研发
      Backend API
      Milvus Retriever
      LLM Client
      Redis Memory
      SQLite Persistence
      Frontend UI 待补充
    测试
      接口测试
      检索测试
      角色隔离测试
      端到端测试待补充
    优化
      Keyword Fallback
      Rerank
      Quality Gate
      Safe Degrade
      Query Rewrite 待补充
    部署
      Docker Compose
      Env Config
      Volume Persistence
      Nginx 待补充
```

