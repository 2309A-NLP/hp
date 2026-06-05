# 工单03 测试说明

## 1. 测试目标

- 验证 表格抽取、Markdown 化、表格 chunk 入库、`rag_ticket03_tables` 检索验证。
- 保证测试口径与当前真实运行结果一致，不把 dry-run、Mock LLM 或待补环境写成已完成。

## 2. 测试命令

- `docker compose -f docker-compose.milvus.yml up -d`
- `python scripts/run_milvus_validation.py`
- `python 工单03_PDF表格解析及检索优化/研发/table_rag_demo.py --pdf <pdf路径> --collection rag_ticket03_tables`

## 3. 测试结果文件

- [`测试结果.md`](./测试结果.md)
- [`测试说明.md`](./测试说明.md)
- [`测试用例.md`](./测试用例.md)

## 4. 截图目录

- [`截图/`](./截图/)
- [`截图说明.md`](./截图说明.md)

## 5. 已完成 / 待补充

- 已完成：已完成真实 Milvus 联调；写入 8 条表格记录，TopK 结果记录在 `测试/测试结果.md`。
- 当前验证级别：真实 Milvus 联调完成 + dry-run 验证
- 待补充：无。
