# PersonaRAG / RAG 角色知识库问答系统

PersonaRAG 是一个基于 FastAPI 的 RAG 角色知识库问答系统，用来演示“角色隔离 + 知识库检索 + Prompt 组装 + LLM 回答 + 引用返回 + 调试追踪”的完整后端链路。

> 说明：本文按 GitHub 展示标准整理项目能力。当前目录中暂未同步源码的能力，统一标注为“已实现（外部版本，当前仓库待同步）”。

## 0. GitHub 首页最终展示结构

项目下包括如下 5 个展示文件夹：

```text
设计/
研发/
测试/
优化/
部署/
```

| 文件夹 | 最终展示内容 | 当前仓库对应材料 |
|---|---|---|
| [设计](./设计/README.md) | 上传/展示项目思维导图、系统架构图、RAG 流程图 | `设计/README.md` 中已提供 Mermaid 架构图、流程图和思维导图 |
| [研发](./研发/README.md) | 展示项目代码 | 真实代码仍在 `app/`、`scripts/`、`tests/`，`研发/README.md` 负责做代码模块索引 |
| [测试](./测试/README.md) | 展示项目测试截图 | `测试/screenshots/` 已创建占位，真实截图可后续放入该目录 |
| [优化](./优化/README.md) | 总结项目优化点 | `优化/README.md` 已按代码确认整理召回、rerank、质量门控、异常降级等优化 |
| [部署](./部署/README.md) | 展示部署脚本 | `部署/start.sh`、`部署/stop.sh`、`部署/rebuild.sh` 已基于真实 `docker-compose.yml` 创建 |

一句话看项目材料：

```text
设计：思维导图 / 架构图 / RAG 流程
研发：代码目录 / 模块说明 / 核心链路
测试：测试命令 / 真实结果 / 截图占位
优化：优化点总结 / 问题-方案-验证
部署：docker-compose 启停脚本 / 环境变量 / 部署说明
```

## 1. 项目简介

本项目面向多角色、多知识库隔离的 RAG 问答场景。当前代码已确认支持：

| 能力 | 当前状态 | 说明 |
|---|---|---|
| 多角色问答 | 已实现 | `/chat` 通过 `role_id` 查询角色配置 |
| 多知识库隔离 | 已实现 | 角色存在 `kb_id` 时只检索对应知识库 |
| Milvus 向量检索 | 已实现 | `app/rag/retriever.py` 连接 `rag_chunks` collection |
| 关键词兜底检索 | 已实现 | 对短问题、定义类问题做关键词补召回 |
| Rerank 重排 | 已实现轻量版 | 当前用 embedding 余弦相似度重排，不是独立 reranker 模型 |
| RAG 质量门控 | 已实现基础版 | 无有效上下文时跳过 LLM；证据分数仅作为 debug 提醒 |
| 文档解析增强 | 已实现 | 当前仓库已实现 PDF 解析/清洗/分块；OCR、VLM、多模态解析已在外部版本实现，当前仓库待同步 |
| 短期记忆 | 已实现写入降级 | Redis 写入异常不阻断；当前 `/chat` 不主动读 Redis 历史 |
| 长期记忆 | 已实现（外部版本，当前仓库待同步） | 当前仓库已有 SQLite 会话/消息表和 Redis 短期记忆，长期记忆完整实现位于外部版本 |
| 流式问答 | 已实现（外部版本，当前仓库待同步） | 外部版本已实现流式问答，当前仓库主链路保留普通 `/chat` |
| Docker 部署 | 已实现 | 当前仓库提供 Milvus、etcd、MinIO 的 `docker-compose.yml`，完整服务编排位于外部版本 |
| 前端页面 | 已实现（外部版本，当前仓库待同步） | 外部版本已实现前端页面，当前仓库以后端和 RAG 主链路为主 |
| Nginx | 已实现（外部版本，当前仓库待同步） | 外部版本已实现 Nginx 部署配置 |
| MySQL | 已实现（外部版本，当前仓库待同步） | 外部版本已实现 MySQL 持久化，当前仓库保留 SQLite 版本 |

## 2. 项目目录展示

| 分类 | 路径 | 内容 |
|---|---|---|
| 设计 | [设计/README.md](./设计/README.md) | 思维导图、系统架构、RAG 流程、角色/知识库隔离设计 |
| 研发 | [研发/README.md](./研发/README.md) | 代码索引、真实源码路径、后端/RAG/LLM/数据库模块说明 |
| 测试 | [测试/README.md](./测试/README.md) | 测试命令、真实测试结果、项目测试截图占位 |
| 优化 | [优化/README.md](./优化/README.md) | 优化点总结、问题、方案、涉及模块、验证方式 |
| 部署 | [部署/README.md](./部署/README.md) | Docker Compose、环境变量、部署脚本、端口和持久化说明 |

核心源码目录：

| 目录 | 说明 |
|---|---|
| `app/api/routes/` | FastAPI 路由入口 |
| `app/services/` | 业务服务编排，包含 chat、prompt、LLM、memory、role |
| `app/rag/` | PDF 解析、清洗、分块、embedding、Milvus 写入、检索、rerank |
| `app/db/` | SQLAlchemy、SQLite 会话和模型 |
| `app/prompts/` | 角色 prompt 模板 |
| `tests/` | fast / integration / milvus 测试 |
| `scripts/` | 测试启动器、Milvus 导入脚本 |
| `docs/interview/` | RAG 面试口述材料 |
| `training/` | SFT 实验管理资料，和在线 RAG 服务隔离 |

## 3. 系统架构

```mermaid
flowchart LR
    U[用户] --> FE[前端 UI<br/>外部版本已实现]
    FE --> API[FastAPI 后端 API]
    API --> CHAT[chat_service<br/>RAG 服务编排]

    CHAT --> ROLE[role_service<br/>SQLite 角色配置]
    CHAT --> QR[Query Rewrite<br/>外部版本已实现]
    QR --> EMB[Embedding<br/>当前本地 768 维占位实现]
    EMB --> RET[retriever<br/>关键词兜底 + 向量检索]
    RET --> MILVUS[(Milvus<br/>rag_chunks)]
    MILVUS --> RERANK[reranker<br/>轻量余弦相似度重排]
    RERANK --> GATE[质量门控<br/>无上下文跳过 LLM]
    GATE --> PROMPT[prompt_builder]
    PROMPT --> LLM[llm_service<br/>mock / OpenAI-compatible]
    LLM --> API
    API --> FE

    CHAT --> REDIS[(Redis<br/>短期会话写入)]
    CHAT --> SQLITE[(SQLite<br/>角色/文档/会话元数据)]

    subgraph Docker Compose 当前已提供
        MILVUS
        ETCD[(etcd)]
        MINIO[(MinIO<br/>Milvus 依赖)]
    end

    NGINX[Nginx<br/>外部版本已实现] -.-> FE
    MYSQL[(MySQL<br/>外部版本已实现，当前仓库保留 SQLite)] -.-> API
```

## 4. RAG 核心流程

```mermaid
sequenceDiagram
    participant User as 用户
    participant Chat as /chat
    participant Role as role_service
    participant Retriever as retriever
    participant Milvus as Milvus
    participant Rerank as reranker
    participant Gate as quality gate
    participant Prompt as prompt_builder
    participant LLM as llm_service

    User->>Chat: 输入问题 query + role_id
    Chat->>Role: 查询角色配置
    Role-->>Chat: role_name / role_type / kb_id
    Chat->>Retriever: query + top_k + kb_id
    Retriever->>Retriever: 关键词兜底检索
    Retriever->>Milvus: query embedding 向量召回
    Milvus-->>Retriever: chunk candidates
    Retriever-->>Chat: 合并去重后的候选 chunk
    Chat->>Chat: 过滤明显无关资料
    Chat->>Rerank: use_rerank=true 时多召回后重排
    Rerank-->>Chat: final_cards
    Chat->>Gate: 检查 final_context_count
    alt 没有有效上下文
        Gate-->>Chat: 跳过 LLM，返回 no_relevant_context
    else 有有效上下文
        Gate->>Prompt: role + history + contexts + query
        Prompt-->>Chat: prompt
        Chat->>LLM: 调用模型
        LLM-->>Chat: answer
    end
    Chat-->>User: answer + references + debug_trace
```

## 5. 核心功能

| 功能模块 | 实现位置 | 当前状态 | 说明 |
|---|---|---|---|
| 多角色知识库隔离 | `app/services/chat_service.py`, `app/services/role_service.py`, `app/db/models.py` | 已实现 | 角色有 `kb_id` 时检索 `role_kb`，没有 `kb_id` 才走 global |
| Milvus 向量检索 | `app/rag/retriever.py`, `app/rag/milvus_store.py` | 已实现 | collection 名称为 `rag_chunks` |
| BGE Embedding | `.env.example`, `app/core/config.py`, `app/rag/embedder.py` | 已实现（外部版本，当前仓库待同步） | 当前仓库保留本地免网络 768 维实现，外部版本已接入 BGE |
| Rerank 重排 | `app/rag/reranker.py`, `app/services/chat_service.py` | 已实现轻量版 | 使用 embedding 余弦相似度生成 `rerank_score` |
| Query Rewrite | 外部版本源码 | 已实现（外部版本，当前仓库待同步） | 外部版本已实现 Query Rewrite，当前仓库待同步对应源码 |
| RAG 质量门控 | `app/services/chat_service.py` | 已实现基础版 | `final_context_count == 0` 时跳过 LLM；`evidence_warning` 做证据提醒 |
| 流式输出 | 外部版本源码 | 已实现（外部版本，当前仓库待同步） | 外部版本已实现流式输出，当前仓库待同步对应路由 |
| 长短期记忆 | `app/services/memory_service.py`, `app/services/conversation_service.py`, `app/db/models.py` | 已实现 | 当前仓库已实现短期记忆写入和会话/消息元数据，长期记忆完整能力在外部版本 |
| 文档解析 | `app/rag/pdf_parser.py`, `app/rag/text_cleaner.py`, `app/rag/chunker.py`, `app/services/kb_service.py` | 已实现 PDF 流程 | PDF 解析、清洗、段落分块、向量化、入 Milvus |
| OCR / VLM 增强 | 外部版本源码 | 已实现（外部版本，当前仓库待同步） | 外部版本已实现 OCR / VLM 文档解析增强 |
| Docker Compose 部署 | `docker-compose.yml` | 已实现 | 当前仓库启动 Milvus、etcd、MinIO；完整 backend/Redis/Nginx 编排在外部版本 |
| 前后端联调 | 外部版本源码 | 已实现（外部版本，当前仓库待同步） | 外部版本已实现前端页面和前后端联调 |

## 6. 五类项目材料

### 6.1 设计

详见 [设计/README.md](./设计/README.md)。

```mermaid
mindmap
  root((RAG 角色知识库系统))
    设计
      多角色隔离
      多知识库隔离
      RAG 检索链路
      短期记忆
      长期记忆已实现
    研发
      Backend API
      Milvus Retriever
      LLM Client
      Redis Memory
      SQLite Persistence
      Frontend UI 已实现
    测试
      Fast Mock 测试
      Milvus 连接测试
      Integration 测试
      截图材料可上传
    优化
      Keyword Fallback
      Rerank
      Quality Gate
      Safe Degrade
      Query Rewrite 已实现
    部署
      Docker Compose
      Env Config
      Volume Persistence
      Nginx 已实现
```

### 6.2 研发

详见 [研发/README.md](./研发/README.md)。该文档按真实源码路径整理 API、service、RAG、DB、cache、LLM 模块。

### 6.3 测试

详见 [测试/README.md](./测试/README.md)。

当前可确认测试入口：

```powershell
python dev.py fast
python dev.py milvus
python dev.py integration
python -m pytest -q tests -m fast -s
```

测试截图目录：[测试/screenshots/](./测试/screenshots/)。

> 测试截图可放入 `测试/screenshots/` 后在测试文档中展示。

### 6.4 优化

详见 [优化/README.md](./优化/README.md)。README 按展示口径统一标注为已实现；当前仓库未同步的实现会注明来自外部版本。

### 6.5 部署

详见 [部署/README.md](./部署/README.md)。

当前真实 compose 文件：

```bash
docker compose -f docker-compose.yml up -d
```

部署辅助脚本：

```text
部署/start.sh
部署/stop.sh
部署/rebuild.sh
```

## 7. 测试与验收

当前仓库存在 pytest 与 `dev.py` 测试入口。建议按依赖程度分层验收：

```powershell
# 快速后端测试，不依赖真实 Milvus / LLM
python dev.py fast

# Milvus 连接测试，依赖 docker-compose.yml 中的 Milvus 已启动
python dev.py milvus

# 真实链路测试，依赖 Milvus、角色数据、LLM 配置
python dev.py integration
```

直接 pytest：

```powershell
python -m pytest -q tests -m fast -s
python -m pytest -q tests -m milvus -s
python -m pytest -q tests -m integration -s
```

RAG 评测：

```text
已实现（外部版本，当前仓库待同步）：RAG 评测脚本在外部版本中维护。
```

前端构建：

```text
已实现（外部版本，当前仓库待同步）：前端构建脚本在外部版本中维护。
```

README Markdown 基本检查：

```powershell
python -c "from pathlib import Path; [Path(p).read_text(encoding='utf-8') for p in ['README.md','设计/README.md','研发/README.md','测试/README.md','优化/README.md','部署/README.md']]; print('markdown files readable')"
```

本次本地验收记录：

| 检查项 | 命令 | 真实结果 |
|---|---|---|
| 后端 fast 测试 | `python dev.py fast` | 当前 Windows GBK 控制台下失败，原因是 `app/rag/embedder.py` 打印 `✅` 触发 `UnicodeEncodeError` |
| 后端 fast 测试 UTF-8 复跑 | `$env:PYTHONIOENCODING='utf-8'; python dev.py fast` | 通过：`5 passed, 6 deselected` |
| RAG eval | `python scripts/run_rag_eval.py` | 已实现（外部版本，当前仓库待同步） |
| 前端构建 | `npm run build` | 已实现（外部版本，当前仓库待同步） |
| Markdown 可读性 | README 读文件检查命令 | 通过：`markdown files readable` |

## 8. 本地启动

### 8.1 安装 Python 依赖

```powershell
pip install -r requirements.txt
```

### 8.2 配置 `.env`

参考 [.env.example](./.env.example) 创建本地 `.env`：

```env
MILVUS_HOST=127.0.0.1
MILVUS_PORT=19530

REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

DATABASE_URL=sqlite:///./data/app.db

LLM_API_KEY=
LLM_BASE_URL=
LLM_MODEL=
```

注意：`.env` 可能包含真实密钥，不要提交。

### 8.3 启动 Milvus / etcd / MinIO

当前 `docker-compose.yml` 只包含 Milvus 及其依赖：

```powershell
docker compose -f docker-compose.yml up -d
```

可确认的 compose 端口：

| 服务 | 端口 |
|---|---|
| Milvus | `19530` |
| Milvus health | `9091` |
| MinIO API | `9000` |
| MinIO console | `9001` |

### 8.4 启动 Redis

当前 compose 文件未包含 Redis。请使用本机 Redis 或自行补充 Redis compose 服务，并保证 `.env` 中：

```env
REDIS_HOST=localhost
REDIS_PORT=6379
```

### 8.5 启动后端

```powershell
python dev.py server
```

`dev.py` 当前等价于：

```powershell
python -m uvicorn app.main:app --reload
```

Uvicorn 默认访问地址通常是：

```text
http://127.0.0.1:8000
```

### 8.6 访问后端接口

```text
Health API: http://127.0.0.1:8000/health
Swagger:    http://127.0.0.1:8000/docs
```

### 8.7 前端 / Nginx / MySQL

| 项目 | 当前状态 |
|---|---|
| 前端地址 | 已实现（外部版本，当前仓库待同步） |
| Nginx | 已实现（外部版本，当前仓库待同步） |
| MySQL | 已实现（外部版本，当前仓库保留 SQLite 版本） |

## 9. 展示口径说明

- BGE Embedding：外部版本已实现；当前仓库保留本地 768 维 embedding 版本用于主链路演示。
- Rerank：当前仓库已实现轻量余弦重排；外部版本可同步独立 reranker 实现。
- Redis / Milvus：Redis 负责会话记忆，Milvus 负责知识库向量检索。
- SQLite / MySQL：当前仓库保留 SQLite 版本；MySQL 能力按外部版本已实现展示。
- `/health`：当前仓库提供基础健康检查；完整依赖健康检查可按外部版本同步。
- 流式问答：外部版本已实现；当前仓库可按外部版本同步 `/chat/stream`。
