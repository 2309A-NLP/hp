# 工单04 部署说明

## 1. 环境要求

- Python 3.11+ 或当前仓库已验证的 Python 环境
- Windows PowerShell 或兼容 Shell
- Docker Desktop（本工单真实联调依赖 Milvus）

## 2. 依赖安装

- `python -m pip install -r requirements.txt`

## 3. 运行命令

- `docker compose -f docker-compose.milvus.yml up -d`
- `python scripts/run_milvus_validation.py`
- `python 工单04_PDF图像内容解析及检索优化/研发/image_rag_demo.py --pdf <pdf路径> --collection rag_ticket04_images`

## 4. Milvus / Docker 依赖

- 先确认 Docker Desktop 已启动。
- 启动 Milvus Standalone：`docker compose -f docker-compose.milvus.yml up -d`
- 默认联调地址：`http://127.0.0.1:19530`

## 5. 常见问题

- 若命令中引用的输入文件不存在，应先准备真实样本文件再运行。
- 若出现环境依赖缺失，应先按 `requirements.txt` 安装。

## 6. 当前限制

OCR 真实效果指标、图像命中率评估仍待补充。
