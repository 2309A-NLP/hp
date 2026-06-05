# 工单03 优化说明

| 优化点 | 问题 | 方案 | 模块 | 验证口径 |
| --- | --- | --- | --- | --- |
| 表格结构化 | 原始 PDF 表格不可直接检索 | 统一转 Markdown 后切 chunk | `common/parsers/table_parser.py` | Milvus 链路验证 |
| 业务数据对齐 | 历史脚本误把工单 PDF 当作业务 PDF | 改为强制显式传入真实业务 PDF | `scripts/run_milvus_validation.py` | 参数校验 + 待真实 PDF 复跑 |
