# 研发材料

## 技术栈

| 分类 | 当前技术 |
|---|---|
| Web 框架 | FastAPI / Uvicorn |
| 数据库 | SQLite + SQLAlchemy |
| 缓存 | Redis 客户端配置已实现 |
| 向量库 | Milvus |
| 文档解析 | PyMuPDF |
| RAG | chunk、embedding、retriever、rerank、prompt builder |
| LLM 接入 | mock / OpenAI-compatible API |
| 测试 | pytest marker：fast / integration / milvus |
| 部署依赖 | Docker Compose 启动 Milvus、etcd、MinIO |

## 后端模块表

| 模块 | 真实路径 | 说明 |
|---|---|---|
| 应用入口 | `app/main.py` | 创建 FastAPI 应用，注册路由，提供 `/health` |
| 对话路由 | `app/api/routes/chat.py` | `/chat` 请求模型和入口 |
| 知识库路由 | `app/api/routes/kb.py` | PDF 上传、文档列表、文档删除 |
| 搜索路由 | `app/api/routes/search.py` | 直接测试检索与 rerank |
| 角色路由 | `app/api/routes/roles.py` | 查询角色列表 |
| Prompt 预览 | `app/api/routes/prompt.py` | 当前实现需要后续校验参数适配 |
| 会话路由 | `app/api/routes/conversations.py` | 会话创建、列表、详情 |
| 对话编排 | `app/services/chat_service.py` | `/chat` 主链路总编排 |
| 知识库服务 | `app/services/kb_service.py` | PDF 入库：解析、清洗、分块、向量化、写 Milvus |
| Prompt 构建 | `app/services/prompt_builder.py` | 组装角色、历史、知识库资料和用户问题 |
| LLM 调用 | `app/services/llm_service.py` | mock / OpenAI-compatible 调用 |
| Redis 记忆 | `app/services/memory_service.py` | Redis 读写与异常降级 |
| 角色服务 | `app/services/role_service.py` | 数据库查询角色 |
| 会话服务 | `app/services/conversation_service.py` | SQLite 会话和消息保存 |

## RAG 模块表

| 模块 | 真实路径 | 说明 |
|---|---|---|
| PDF 解析 | `app/rag/pdf_parser.py` | PyMuPDF 按页提取文本 |
| 文本清洗 | `app/rag/text_cleaner.py` | 清理空行、多余空格、短页眉页脚 |
| 文本分块 | `app/rag/chunker.py` | 支持固定长度分块和段落分块 |
| Embedding | `app/rag/embedder.py` | 当前本地免网络 768 维占位实现 |
| Milvus 写入 | `app/rag/milvus_store.py` | 创建/插入/删除 `rag_chunks` |
| 检索 | `app/rag/retriever.py` | 关键词兜底 + 向量检索 + 去重排序 |
| 重排 | `app/rag/reranker.py` | 使用 embedding 余弦相似度生成 `rerank_score` |

## 前端模块表

| 模块 | 当前状态 | 说明 |
|---|---|---|
| 独立前端源码 | 待补充 | 当前仓库未发现 `package.json`、`src/`、`app/static/` 等真实前端源码 |
| 前端构建脚本 | 待补充 | 当前仓库未发现 `npm run build` 可用依据 |
| 联调方式 | 已可通过后端工具 | 可使用 Swagger `/docs` 或 API 客户端调用 |
| 截图材料 | 待补充 | 请把真实截图放到 `测试/screenshots/` |

## RAG 核心链路说明

```text
/chat
  ↓
chat_service.chat()
  ↓
role_service.get_role_by_id()
  ↓
retriever.search(query, top_k, kb_id)
  ↓
chat_service 相关性过滤
  ↓
reranker.rerank() 可选
  ↓
prompt_builder.build_prompt()
  ↓
llm_service.call_llm()
  ↓
memory_service.add_message()
  ↓
answer + references + debug_trace
```

## 当前可展示的研发贡献表述

可以这样写：

- 参与实现 FastAPI 后端 API、RAG 检索链路、Milvus 文档入库和对话主流程。
- 参与实现角色与知识库 `kb_id` 隔离，避免不同角色之间串用知识库。
- 参与实现 `debug_trace`，用于观察召回、过滤、上下文、引用和 LLM 状态。
- 参与实现 fast mock 测试，覆盖角色不存在、无相关资料、top_k、rerank 等关键分支。

不建议这样写：

- 不要写“公司级平台负责人”。
- 不要写“已完成生产级前后端全链路部署”。
- 不要写“已接入 MySQL、Nginx、OCR、VLM”，当前仓库没有真实证据。

