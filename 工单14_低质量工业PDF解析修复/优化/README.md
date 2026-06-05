# 工单14 优化说明

| 优化点 | 问题 | 方案 | 涉及模块 | 验证方式 |
| --- | --- | --- | --- | --- |
| 解析兜底 | 低质量扫描件文本层不可用 | 增加质量诊断与 OCR fallback 决策 | `common/parsers/low_quality_pdf_parser.py` | 诊断输出验证 |
