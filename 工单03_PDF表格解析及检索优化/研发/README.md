# 工单03 研发说明

## 1. 实现内容

- 实现 PDF 表格抽取、Markdown 化、表格 chunk 构建、Milvus 入库与 TopK 检索返回。
- 当前实现严格基于仓库中已存在的真实脚本与说明文档，不补写不存在的模块。

## 2. 核心代码路径

- `table_rag_pipeline.py`
- `table_rag_demo.py`
- `changed_files.md`
- `core_logic.md`

## 3. 模块职责

- `table_rag_pipeline.py`：见 `工单03_PDF表格解析及检索优化/研发/table_rag_pipeline.py`。
- `table_rag_demo.py`：见 `工单03_PDF表格解析及检索优化/研发/table_rag_demo.py`。
- `changed_files.md`：见 `工单03_PDF表格解析及检索优化/研发/changed_files.md`。
- `core_logic.md`：见 `工单03_PDF表格解析及检索优化/研发/core_logic.md`。

## 4. 运行方式

- `docker compose -f docker-compose.milvus.yml up -d`
- `python scripts/run_milvus_validation.py`
- `python 工单03_PDF表格解析及检索优化/研发/table_rag_demo.py --pdf <pdf路径> --collection rag_ticket03_tables`

## 5. 当前限制

正式召回率、人工标注命中率仍待补充。
