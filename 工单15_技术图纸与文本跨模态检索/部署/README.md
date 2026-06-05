# 工单15 部署说明

## 运行要求

- Python 3.11+
- Docker Desktop（用于 Milvus）
- 真实业务 PDF

## 命令

```bash
docker compose -f docker-compose.milvus.yml up -d
python 工单15_技术图纸与文本跨模态检索/研发/cross_modal_demo.py --pdf <招股说明书PDF路径> --collection rag_ticket15_cross_modal
python scripts/run_milvus_validation.py --prospectus1 <招股说明书1.pdf> --prospectus2 <招股说明书2.pdf>
```

## 当前说明

- 当前部署口径仅限图文块文本化 + Milvus 检索链路验证。
- 不包含真实 CLIP/VLM 跨模态检索验收。
