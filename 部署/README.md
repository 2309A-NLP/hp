# 部署材料

## 环境要求

| 组件 | 当前要求 |
|---|---|
| Python | 建议 Python 3.10+ |
| 依赖安装 | `pip install -r requirements.txt` |
| Docker | 用于启动 Milvus、etcd、MinIO |
| Redis | 当前 compose 未包含 Redis，请本机启动或自行补充 |
| 数据库 | 当前代码使用 SQLite |
| Nginx | 待补充，仓库未发现配置 |
| MySQL | 待补充，当前未接入 |

## `.env` 配置说明

参考根目录 [.env.example](../.env.example)：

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

EMBEDDING_MODEL=BAAI/bge-m3
RERANK_MODEL=BAAI/bge-reranker-v2-m3
```

注意：

- `.env` 不要提交。
- 当前 `EMBEDDING_MODEL` 和 `RERANK_MODEL` 是配置项，实际运行代码未加载 BGE 或独立 reranker。

## Docker Compose 启动命令

当前真实 compose 文件名：

```text
docker-compose.yml
```

启动 Milvus 依赖：

```bash
docker compose -f docker-compose.yml up -d
```

停止：

```bash
docker compose -f docker-compose.yml down
```

重建/重拉并重启：

```bash
docker compose -f docker-compose.yml pull
docker compose -f docker-compose.yml up -d --force-recreate
```

## 部署脚本

| 脚本 | 作用 |
|---|---|
| `部署/start.sh` | 启动 `docker-compose.yml` 中的服务 |
| `部署/stop.sh` | 停止 `docker-compose.yml` 中的服务 |
| `部署/rebuild.sh` | 拉取镜像并强制重建容器 |

## 后端启动

```bash
python dev.py server
```

或：

```bash
python -m uvicorn app.main:app --reload
```

访问：

```text
Health API: http://127.0.0.1:8000/health
Swagger:    http://127.0.0.1:8000/docs
```

## 端口说明

从 `docker-compose.yml` 可确认的端口：

| 服务 | 端口 |
|---|---|
| Milvus | `19530` |
| Milvus health | `9091` |
| MinIO API | `9000` |
| MinIO console | `9001` |

从 `dev.py` 可确认：

| 服务 | 默认地址 |
|---|---|
| FastAPI dev server | `http://127.0.0.1:8000` |

Redis 端口来自配置：

| 服务 | 默认配置 |
|---|---|
| Redis | `localhost:6379` |

## 数据持久化说明

当前 `.gitignore` 已忽略：

```text
data/
volumes/
*.db
*.sqlite
*.sqlite3
```

`docker-compose.yml` 中 Milvus 相关 volume：

```text
volumes/etcd
volumes/minio
volumes/milvus
```

SQLite 数据默认路径：

```text
data/app.db
```

## 常见问题

### 1. Milvus 连接失败

检查：

```bash
docker compose -f docker-compose.yml ps
```

再运行：

```bash
python dev.py milvus
```

### 2. Redis 连接失败

当前 Redis 不是 compose 服务。Redis 不可用时，`memory_service.py` 会降级，不应阻断主流程，但短期记忆会失效。

### 3. LLM 调用失败

检查 `.env`：

```env
LLM_API_KEY=
LLM_BASE_URL=
LLM_MODEL=
```

如果使用 `LLM_PROVIDER=mock`，会走本地 mock。

### 4. Windows 控制台 Unicode 报错

可临时设置：

```powershell
$env:PYTHONIOENCODING='utf-8'
python dev.py fast
```

## 生产部署注意事项

- 建议补充 backend Dockerfile。
- 建议把 Redis 加入 compose。
- 建议补充 Nginx 反向代理配置。
- 建议将 SQLite 替换为 MySQL/PostgreSQL 后再谈生产多用户。
- 建议配置日志、健康检查、备份和监控。
- 不要提交 `.env`、数据库文件、上传文档、Milvus 本地 volume。

