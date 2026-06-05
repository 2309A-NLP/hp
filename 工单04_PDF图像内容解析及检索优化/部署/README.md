# 工单04 部署说明

## 运行要求

- Python 3.11+
- Docker Desktop（用于 Milvus）
- 真实业务 PDF

## 命令

```bash
docker compose -f docker-compose.milvus.yml up -d
python 工单04_PDF图像内容解析及检索优化/研发/image_rag_demo.py --pdf <招股说明书PDF路径> --collection rag_ticket04_images
python scripts/run_milvus_validation.py --prospectus1 <招股说明书1.pdf> --prospectus2 <招股说明书2.pdf>
```

## 当前说明

- 仓库当前不自带真实招股说明书 PDF；本次验证使用附件目录中的真实 PDF。
- 不允许再用工单 PDF 替代业务 PDF。
