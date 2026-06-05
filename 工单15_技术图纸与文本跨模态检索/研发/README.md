# 工单15 研发说明

## 1. 实现内容

- 实现图纸区域提取、图文块关联、Milvus 入库与跨模态检索演示。
- 当前实现严格基于仓库中已存在的真实脚本与说明文档，不补写不存在的模块。

## 2. 核心代码路径

- `cross_modal_pipeline.py`
- `cross_modal_demo.py`
- `changed_files.md`
- `core_logic.md`

## 3. 模块职责

- `cross_modal_pipeline.py`：见 `工单15_技术图纸与文本跨模态检索/研发/cross_modal_pipeline.py`。
- `cross_modal_demo.py`：见 `工单15_技术图纸与文本跨模态检索/研发/cross_modal_demo.py`。
- `changed_files.md`：见 `工单15_技术图纸与文本跨模态检索/研发/changed_files.md`。
- `core_logic.md`：见 `工单15_技术图纸与文本跨模态检索/研发/core_logic.md`。

## 4. 运行方式

- `docker compose -f docker-compose.milvus.yml up -d`
- `python scripts/run_milvus_validation.py`
- `python 工单15_技术图纸与文本跨模态检索/研发/cross_modal_demo.py --pdf <pdf路径> --collection rag_ticket15_cross_modal`

## 5. 当前限制

正式跨模态 TopK 命中评估、真实视觉编码器评测仍待补充。
