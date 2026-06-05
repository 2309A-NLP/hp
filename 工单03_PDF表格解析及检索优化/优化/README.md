# 工单03 优化说明

| 优化点 | 问题 | 方案 | 涉及模块 | 验证方式 |
| --- | --- | --- | --- | --- |
| 表格结构化 | 原始 PDF 表格不可直接检索 | 统一转 Markdown 再切 chunk | `common/parsers/table_parser.py` | dry-run + 真实 Milvus 联调 |
| 来源可追溯 | 检索命中后难以回页 | source 中保留 page/table 标识 | `工单03_PDF表格解析及检索优化/研发/table_rag_pipeline.py` | TopK 返回结果 |
