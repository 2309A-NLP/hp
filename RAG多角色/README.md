# PersonaRAG — 多角色 RAG 知识库问答系统

> 面向多角色、多知识库隔离的 RAG 问答系统。每个角色拥有独立的 system prompt 和知识库（kb_id），检索时强制按角色过滤，避免串库。
> 完整流水线：Query Rewrite → BM25+向量混合检索 → RRF 融合 → Reranker → Quality Gate → 防幻觉后处理 → 流式输出。

---

## 1. 项目简介

PersonaRAG 是一个支持多角色切换的 RAG（检索增强生成）问答系统。核心设计目标是**知识库隔离**——每个角色绑定独立的 `kb_id`，检索时强制过滤，确保不同角色的知识互不干扰。

**主要能力：**
- 4 个预置角色：AI 项目导师、面试教练、法律顾问、陪伴助手
- 每个角色独立 system prompt + 独立知识库
- 文档上传 / 文本切分 / Embedding / 向量存储 / 向量检索
- BM25 + FAISS + RRF 混合检索
- Embedding 相似度 Reranker
- LLM Query Rewrite
- RAG 质量门控（检索相关性 + 答案 groundedness）
- 防幻觉正则后处理
- 流式 SSE 输出
- Trace 调试 / 批量评测报告
- 服务器日志面板（前端实时查看）

**技术栈：** Python 3.12 · FastAPI · FAISS · BGE Embedding · MiMo LLM · 原生 HTML/JS 前端

---

## 2. 项目目录展示

```
persona-rag-submit/
├── 设计/                       # 设计文档
│   └── README.md               # 系统架构、RAG 流程、角色隔离设计、思维导图
├── 研发/                       # 全部源码
│   ├── app/                    # 后端核心代码（13 个模块，~1400 行）
│   │   ├── config.py           # 角色配置（4 角色 + system prompt + kb_id）
│   │   ├── document.py         # 文档加载（PDF/TXT/MD）+ 文本切分
│   │   ├── embedding.py        # Embedding 接口（BGE / Mock）
│   │   ├── vector_store.py     # 向量存储（FAISS + kb_id 过滤）
│   │   ├── llm.py              # LLM 客户端（OpenAI 兼容 / Mock）
│   │   ├── query_rewrite.py    # LLM Query Rewrite
│   │   ├── retrieval.py        # BM25 + RRF 混合检索
│   │   ├── reranker.py         # Embedding 相似度 Reranker
│   │   ├── quality_gate.py     # 质量门禁（relevance + groundedness）
│   │   ├── postprocess.py      # 防幻觉正则后处理
│   │   ├── trace.py            # Trace / Debug / Eval Report
│   │   ├── log_config.py       # 日志配置（控制台 + 内存缓冲）
│   │   ├── rag.py              # RAG 核心流水线（整合所有模块）
│   │   └── app.py              # FastAPI 后端（6 个 API 接口）
│   ├── static/
│   │   └── index.html          # 前端页面（角色选择 + 聊天 + 日志面板）
│   ├── tests/                  # 测试（3 个文件，39 个用例，全部通过）
│   │   ├── test_role_isolation.py   # 角色配置 + 知识库隔离（11 tests）
│   │   ├── test_retrieval.py        # 向量检索 + BM25 + RRF + Reranker（11 tests）
│   │   └── test_chat_api.py         # API 接口 + Trace + Pipeline（15 tests）
│   ├── data/sample_docs/       # 示例文档
│   ├── requirements.txt
│   └── .env.example            # 环境变量模板
├── 测试/                       # 测试文档 + 截图
│   ├── README.md
│   └── screenshots/
├── 优化/                       # 优化文档
│   └── README.md
├── 部署/                       # 部署脚本 + 文档
│   ├── README.md
│   ├── start.sh
│   ├── stop.sh
│   └── rebuild.sh
└── README.md                   # 本文件
```

| 目录 | 内容 | 文件数 |
|------|------|--------|
| [设计/](./设计/) | 系统架构、RAG 流程、角色隔离设计、思维导图 | 1 |
| [研发/](./研发/) | 全部源码：后端 + 前端 + 测试 + 配置 | 20+ |
| [测试/](./测试/) | 测试分类、pytest 结果（39/39 passed）、截图 | 3 |
| [优化/](./优化/) | 检索优化、Rerank、质量门控、降级策略 | 1 |
| [部署/](./部署/) | 启动脚本、环境配置、部署说明 | 4 |

---

## 3. 系统架构

```mermaid
graph TB
    User["👤 用户"] --> Frontend["🌐 前端<br/>static/index.html"]
    Frontend -->|HTTP/SSE| API["⚡ FastAPI 后端<br/>app/app.py"]

    API --> RAG["🧠 RAG Pipeline<br/>app/rag.py"]

    subgraph RAG 流水线
        QR["Query Rewrite<br/>app/query_rewrite.py"]
        ES["Embedding<br/>app/embedding.py"]
        VS["FAISS 向量检索<br/>app/vector_store.py"]
        BM25["BM25 检索<br/>app/retrieval.py"]
        RRF["RRF 融合<br/>app/retrieval.py"]
        RR["Reranker<br/>app/reranker.py"]
        QG["Quality Gate<br/>app/quality_gate.py"]
        HP["防幻觉后处理<br/>app/postprocess.py"]
        LLM["LLM 生成<br/>app/llm.py"]
    end

    RAG --> QR --> ES --> VS
    ES --> BM25 --> RRF --> RR --> QG --> HP --> LLM
    VS --> RRF

    API --> Config["角色配置<br/>app/config.py"]
    API --> Log["日志系统<br/>app/log_config.py"]
    API --> Trace["Trace / Eval<br/>app/trace.py"]

    style User fill:#EEF2FF,stroke:#4F46E5
    style Frontend fill:#ECFDF5,stroke:#059669
    style API fill:#FFFBEB,stroke:#D97706
    style RAG fill:#FEF2F2,stroke:#E11D48
```

---

## 4. RAG 核心流程

```mermaid
flowchart TD
    A["用户输入问题"] --> B["获取角色配置<br/>role_id → kb_id + system_prompt"]
    B --> C{"Query Rewrite<br/>开启?"}
    C -->|是| D["LLM 改写查询"]
    C -->|否| E["原始查询"]
    D --> F["Embedding 编码"]
    E --> F
    F --> G["FAISS 向量检索<br/>按 kb_id 过滤"]
    F --> H["BM25 关键词检索"]
    G --> I["RRF 融合"]
    H --> I
    I --> J["Reranker 重排序"]
    J --> K["构造 Prompt<br/>= 角色 prompt + 检索上下文 + 用户问题"]
    K --> L["LLM 生成回答"]
    L --> M{"Quality Gate"}
    M -->|通过| N{"防幻觉检查"}
    M -->|警告| O["记录警告，继续"]
    O --> N
    N --> P["返回 answer + sources + warnings"]
```

---

## 5. 核心功能

| 功能模块 | 实现位置 | 说明 |
|----------|----------|------|
| 多角色知识库隔离 | `研发/app/config.py` + `研发/app/vector_store.py` | 4 个角色各有独立 `kb_id`，检索时 FAISS 按 `kb_id` 过滤 |
| FAISS 向量检索 | `研发/app/vector_store.py` | `FAISSVectorStore`，单 index + 映射表实现 kb_id 隔离 |
| BM25 关键词检索 | `研发/app/retrieval.py` | `SimpleBM25`，字符级分词，纯 Python 实现 |
| RRF 融合 | `研发/app/retrieval.py` | `rrf_fusion()`，Reciprocal Rank Fusion 融合向量 + BM25 结果 |
| BGE Embedding | `研发/app/embedding.py` | `BGEEmbedder`（bge-small-zh-v1.5）+ `MockEmbedder`（测试用） |
| Reranker 重排序 | `研发/app/reranker.py` | `rerank_by_similarity()`，embedding 余弦相似度重排序 |
| Query Rewrite | `研发/app/query_rewrite.py` | LLM 改写查询，使其更适合向量检索 |
| RAG 质量门控 | `研发/app/quality_gate.py` | 检查检索相关性 + 答案 groundedness |
| 防幻觉后处理 | `研发/app/postprocess.py` | 正则检测虚假引用、统计数据、绝对化表述 |
| 流式 SSE 输出 | `研发/app/app.py` + `研发/app/llm.py` | `POST /api/chat/stream`，NDJSON 流式 |
| Trace 调试 | `研发/app/trace.py` | 记录流水线每步输入输出、延迟、警告 |
| 批量评测 | `研发/app/trace.py` + `POST /api/eval` | `run_eval()`，输出 Markdown 评测报告 |
| 服务器日志 | `研发/app/log_config.py` + 前端日志面板 | 控制台 + 内存缓冲，前端每 3 秒自动刷新 |
| LLM 接入 | `研发/app/llm.py` | OpenAI 兼容 API（MiMo / DeepSeek / OpenAI 等） |
| 前端 UI | `研发/static/index.html` | 角色选择 + 聊天 + 来源展示 + 日志面板 |

---

## 6. 五类项目材料

| 类别 | 文档 | 说明 |
|------|------|------|
| 📐 设计 | [设计/README.md](./设计/) | 系统架构、RAG 流程、角色隔离设计、思维导图 |
| 💻 研发 | [研发/README.md](./研发/) | 全部源码、后端模块表、前端模块表、技术栈 |
| 🧪 测试 | [测试/README.md](./测试/) | 测试分类、pytest 结果（39/39 passed）、截图 |
| ⚡ 优化 | [优化/README.md](./优化/) | 优化点表格、改动位置、验证方式 |
| 🚀 部署 | [部署/README.md](./部署/) | 启动脚本、环境配置、部署说明 |

---

## 7. 测试与验收

```bash
# 进入研发目录
cd 研发

# 安装依赖
python -m venv ../.venv
source ../.venv/bin/activate
pip install -r requirements.txt

# 运行测试（39 个用例，全部通过）
pytest tests/ -v

# RAG 批量评测（通过 API）
curl -X POST http://localhost:8080/api/eval \
  -H "Content-Type: application/json" \
  -d '{"test_cases": [{"question": "项目管理流程", "role_id": "mentor"}]}'
```

**最新测试结果：**

```
39 passed, 1 warning in 4.19s

tests/test_role_isolation.py    11 passed  — 角色配置 + 知识库隔离
tests/test_retrieval.py         11 passed  — 向量检索 + BM25 + RRF + Reranker
tests/test_chat_api.py          15 passed  — API 接口 + Trace + Pipeline
```

---

## 8. 本地启动

```bash
# 1. 克隆项目
git clone git@github.com:2309A-NLP/liuanhang.git
cd liuanhang

# 2. 创建虚拟环境 + 安装依赖
python -m venv .venv
source .venv/bin/activate
pip install -r 研发/requirements.txt

# 3. 配置环境变量
cp 研发/.env.example 研发/.env
# 编辑 研发/.env，填入 LLM_API_KEY 和 LLM_BASE_URL

# 4. 启动服务
cd 研发
set -a && source .env && set +a
uvicorn app.app:app --host 0.0.0.0 --port 8080

# 5. 访问
# 前端：http://localhost:8080
# API 文档：http://localhost:8080/docs
# 健康检查：http://localhost:8080/api/stats
```

---

## 9. API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/roles` | 获取角色列表 |
| POST | `/api/chat` | 非流式聊天（支持 `enable_trace`） |
| POST | `/api/chat/stream` | 流式聊天（SSE） |
| POST | `/api/upload` | 上传文档到指定知识库 |
| GET | `/api/stats` | 系统状态 + 增强功能开关 |
| GET | `/api/logs?n=50` | 服务器日志 |
| POST | `/api/eval` | 批量评测，返回 Markdown 报告 |

---

## 10. 设计决策

| 决策 | 原因 |
|------|------|
| FAISS 单 index + 映射表 | 简化部署，不需要为每个角色单独建 Milvus collection |
| VectorStore 抽象接口 | 保留替换能力，可接入 Chroma / Milvus |
| Mock 模式 | Embedder 和 LLM 均支持 Mock，单元测试无需真实模型和 API |
| 纯 Python BM25 | 避免外部依赖，字符级分词对中文友好 |
| Embedding Reranker | 无需安装 cross-encoder，用已有 embedder 即可重排序 |
| 环境变量开关 | 所有增强功能可通过 `.env` 开关，关闭后退化为简单向量检索 |
