# 基于 RAG 的多角色扮演智能对话系统

## 项目简介
一个基于 FastAPI + Milvus + Redis 的多角色 RAG 对话系统，支持：
- 3 个角色：虚拟朋友、高血压医生、法律顾问
- PDF 上传自动解析、向量化、入库
- Milvus 语义检索 + BGE-Rerank 重排序
- Redis 短期记忆，多轮对话不“失忆”
- SQLite 元数据管理，会话历史可查

## 技术栈
- **后端**：FastAPI + Uvicorn
- **向量数据库**：Milvus（Ubuntu 虚拟机）
- **Embedding**：BGE-small-zh / text2vec-base-chinese
- **缓存**：Redis（Windows 本地）
- **元数据库**：SQLite + SQLAlchemy
- **PDF 解析**：PyMuPDF

## 环境要求
- Windows 10/11 + Python 3.10+
- Ubuntu 虚拟机（运行 Milvus）
- Redis for Windows

## 快速启动

### 1. 启动 Milvus（Ubuntu 虚拟机）
```bash
cd ~
docker compose up -d
---

## 开发与测试命令

### 1. 启动后端服务

在项目根目录运行：

```powershell
python -m uvicorn app.main:app --reload