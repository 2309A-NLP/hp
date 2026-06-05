# 工单04 core_logic

## 主流程

1. 读取输入文档、数据集或请求参数。
2. 通过 `common/parsers/`、`common/rag_core/` 做结构化与 chunk 化。
3. 通过 `common/milvus_store/` 与 `common/retrievers/` 完成入库和检索。
4. 通过 `common/evaluators/` 输出评估数据，真实未运行项标注为“待运行后补充”。
