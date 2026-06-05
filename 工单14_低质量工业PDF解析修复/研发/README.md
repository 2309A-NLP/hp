# 工单14 研发说明

## 1. 实现内容

- 实现 PDF 质量检测、扫描件判断、OCR fallback 判断与图文块关联诊断。
- 当前实现严格基于仓库中已存在的真实脚本与说明文档，不补写不存在的模块。

## 2. 核心代码路径

- `industrial_pdf_repair_demo.py`
- `changed_files.md`
- `core_logic.md`

## 3. 模块职责

- `industrial_pdf_repair_demo.py`：见 `工单14_低质量工业PDF解析修复/研发/industrial_pdf_repair_demo.py`。
- `changed_files.md`：见 `工单14_低质量工业PDF解析修复/研发/changed_files.md`。
- `core_logic.md`：见 `工单14_低质量工业PDF解析修复/研发/core_logic.md`。

## 4. 运行方式

- `python 工单14_低质量工业PDF解析修复/研发/industrial_pdf_repair_demo.py --pdf <pdf路径>`

## 5. 当前限制

OCR fallback 效果、解析前后保留率统计仍待补充。
