# 工单04 优化说明

| 优化点 | 问题 | 方案 | 涉及模块 | 验证方式 |
| --- | --- | --- | --- | --- |
| 图像可检索化 | 图片无法直接文本检索 | 为图片生成描述文本与页码上下文 | `工单04_PDF图像内容解析及检索优化/研发/image_rag_pipeline.py` | 真实 Milvus 联调 |
| 结果解释性 | 命中结果缺少页码 | source 中保留 page/image 标识 | `common/parsers/image_ocr_parser.py` | TopK 结果核对 |
