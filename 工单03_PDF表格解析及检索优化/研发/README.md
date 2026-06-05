# 工单03 研发说明

## 当前交付

- PDF 表格抽取与 Markdown 化
- 表格 chunk 入库 `rag_ticket03_tables`
- TopK 检索脚本
- Milvus 链路验证脚本接入

## 当前口径

- 当前可以写“已基于真实招股说明书完成 Milvus TopK 联调并产出结果”。
- 不允许再把工单 PDF 当作业务 PDF。

## 运行命令

```bash
python 工单03_PDF表格解析及检索优化/研发/table_rag_demo.py --pdf <招股说明书PDF路径> --collection rag_ticket03_tables
python scripts/run_milvus_validation.py --prospectus1 <招股说明书1.pdf> --prospectus2 <招股说明书2.pdf>
```

## 当前限制

- 仓库当前未内置真实招股说明书 PDF，但已使用附件目录中的真实 PDF 完成联调。
- 当前结果仍需人工验收和检索精度优化，不能直接当作最终签收结论。
