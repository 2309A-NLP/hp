# 部署文档

## 1. 环境要求

| 项目 | 要求 |
|------|------|
| Python | 3.10+ |
| 操作系统 | Linux / macOS / Windows (WSL) |
| 内存 | ≥ 2GB（Mock 模式）；≥ 4GB（BGE Embedding 模式） |
| 磁盘 | ≥ 500MB（含依赖） |

---

## 2. .env 配置说明

```bash
# LLM 配置（必填）
LLM_API_KEY=your-api-key-here        # OpenAI 兼容 API Key
LLM_BASE_URL=https://api.example.com/v1  # API 端点
LLM_MODEL=model-name                  # 模型名称

# Embedding 模式
USE_MOCK_EMBEDDER=true                # true=Mock（无需下载模型）; false=BGE

# LLM 模式
USE_MOCK_LLM=false                    # true=Mock（不调用真实 API）; false=真实 API

# 增强功能开关（全部可选）
USE_QUERY_REWRITE=true                # LLM 查询改写
USE_HYBRID=true                       # BM25 + RRF 混合检索
USE_RERANKER=true                     # Embedding 重排序
USE_QUALITY_GATE=true                 # 质量门禁
USE_POSTPROCESS=true                  # 防幻觉后处理

# 日志级别
LOG_LEVEL=INFO                        # DEBUG / INFO / WARNING / ERROR
```

---

## 3. 启动命令

### 3.1 快速启动（开发模式）

```bash
cd persona-rag-submit
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp 研发/.env.example 研发/.env
# 编辑 研发/.env 填入真实配置
set -a && source .env && set +a
uvicorn app.app:app --host 0.0.0.0 --port 8080 --reload
```

### 3.2 使用部署脚本

```bash
# 启动
bash 部署/start.sh

# 停止
bash 部署/stop.sh

# 重新构建
bash 部署/rebuild.sh
```

---

## 4. 端口说明

| 服务 | 端口 | 说明 |
|------|------|------|
| FastAPI | 8080 | 后端 API + 前端静态文件 |
| 前端 | 8080 | 随 FastAPI 一起提供（`/` 路径） |
| API 文档 | 8080 | `/docs`（Swagger UI） |

---

## 5. API 端点

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/` | 前端页面 |
| GET | `/api/roles` | 角色列表 |
| POST | `/api/chat` | 非流式聊天 |
| POST | `/api/chat/stream` | 流式聊天（SSE） |
| POST | `/api/upload` | 上传文档 |
| GET | `/api/stats` | 系统状态 |
| GET | `/api/logs` | 服务器日志 |
| POST | `/api/eval` | 批量评测 |

---

## 6. 数据持久化

当前版本使用 FAISS 内存向量存储，**重启后数据丢失**。

如需持久化：
- 方案 1：定期 pickle FAISS index 到磁盘
- 方案 2：替换为 Milvus / Chroma（保留 `VectorStore` 抽象接口）
- 方案 3：文档上传后保存原始文件到 `data/` 目录，重启后重新构建索引

---

## 7. 常见问题

### Q: 启动报错 `ModuleNotFoundError: No module named 'faiss'`
A: 安装 faiss-cpu：`pip install faiss-cpu`

### Q: LLM 返回 401 Invalid API Key
A: 检查 `研发/.env` 中的 `LLM_API_KEY` 和 `LLM_BASE_URL` 是否正确。

### Q: LLM 返回空回答
A: 如果使用 MiMo 等推理模型，`max_tokens` 需要足够大（≥ 2048），因为 thinking 会消耗 token。当前默认 4096。

### Q: 流式输出报 UTF-8 解码错误
A: 已在 `app/llm.py` 中修复（字节缓冲 + 按行分割）。如仍有问题，检查 Python 版本 ≥ 3.10。

### Q: 前端日志面板不更新
A: 检查 `/api/logs` 是否可访问。日志面板每 3 秒自动刷新，也可手动点击"刷新"按钮。

---

## 8. 生产部署注意事项

1. **API Key 安全**：不要将 `研发/.env` 提交到 Git，使用 `研发/.env.example` 作为模板
2. **CORS**：如需跨域访问，在 `app.py` 中添加 CORS middleware
3. **HTTPS**：生产环境建议在前端加 Nginx 反向代理，配置 SSL
4. **日志持久化**：当前日志仅存内存（最近 200 条），生产环境建议接入文件日志或 ELK
5. **向量存储**：生产环境建议替换为 Milvus，保留 `VectorStore` 抽象接口
6. **并发**：uvicorn 默认单 worker，生产环境建议 `--workers 4`
7. **健康检查**：`GET /api/stats` 可作为健康检查端点
