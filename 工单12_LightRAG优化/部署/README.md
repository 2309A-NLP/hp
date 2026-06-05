# 工单12 部署说明

## 1. 环境要求

- Python 3.11+ 或当前仓库已验证的 Python 环境
- Windows PowerShell 或兼容 Shell
- Docker Desktop（仅在后续补 Milvus 相关链路时需要）

## 2. 依赖安装

- `python -m pip install -r requirements.txt`

## 3. 运行命令

- `python 工单12_LightRAG优化/研发/lightrag_demo.py --document tmp/ticket12_sample.txt`
- `python 工单12_LightRAG优化/研发/incremental_update_demo.py --document tmp/ticket12_sample.txt`

## 4. Milvus / Docker 依赖

- 当前工单的已验证链路不强依赖 Milvus。
- 如后续补充与 Milvus 相关的脚本联调，可使用：`docker compose -f docker-compose.milvus.yml up -d`。

## 5. 常见问题

- 若命令中引用的输入文件不存在，应先准备真实样本文件再运行。
- 若出现环境依赖缺失，应先按 `requirements.txt` 安装。

## 6. 当前限制

实体归一化、真实复杂问答集对比仍待补充。
