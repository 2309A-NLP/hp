# 工单04 研发说明

## 1. 实现内容

- 实现 PDF 图片提取、图像描述文本生成、Milvus 入库与图像相关问题检索。
- 当前实现严格基于仓库中已存在的真实脚本与说明文档，不补写不存在的模块。

## 2. 核心代码路径

- `image_rag_pipeline.py`
- `image_rag_demo.py`
- `changed_files.md`
- `core_logic.md`

## 3. 模块职责

- `image_rag_pipeline.py`：见 `工单04_PDF图像内容解析及检索优化/研发/image_rag_pipeline.py`。
- `image_rag_demo.py`：见 `工单04_PDF图像内容解析及检索优化/研发/image_rag_demo.py`。
- `changed_files.md`：见 `工单04_PDF图像内容解析及检索优化/研发/changed_files.md`。
- `core_logic.md`：见 `工单04_PDF图像内容解析及检索优化/研发/core_logic.md`。

## 4. 运行方式

- `docker compose -f docker-compose.milvus.yml up -d`
- `python scripts/run_milvus_validation.py`
- `python 工单04_PDF图像内容解析及检索优化/研发/image_rag_demo.py --pdf <pdf路径> --collection rag_ticket04_images`

## 5. 当前限制

OCR 真实效果指标、图像命中率评估仍待补充。
