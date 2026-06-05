# 工单03 设计说明

## 1. 工单目标

实现 PDF 表格抽取、Markdown 化、表格 chunk 构建、Milvus 入库与 TopK 检索返回。

## 2. 需求分析

- 方向：PDF 表格解析 + Milvus 表格检索
- 交付目标：围绕当前仓库已有脚本与文档形成可演示、可解释、可上交的材料包。
- 验收重点：表格抽取、Markdown 化、表格 chunk 入库、`rag_ticket03_tables` 检索验证。

## 3. 技术方案

- 复用 `common/` 下的解析、检索、Milvus、RAG 核心模块。
- 研发实现集中在 `研发/` 目录的真实脚本中。
- 测试证据以 `测试/测试结果.md`、`测试/截图说明.md` 和 `测试/截图/` 为准。

## 4. 流程图 Mermaid

```mermaid
flowchart LR
    A["输入数据"] --> B["解析/抽取"]
    B --> C["chunk 构建"]
    C --> D["Embedding"]
    D --> E["Milvus 或本地样例验证"]
    E --> F["TopK / 评估结果"]
    F --> G["测试结果与说明文档"]
```

## 5. 数据流说明

PDF -> 表格抽取 -> Markdown -> chunk -> embedding -> Milvus -> TopK -> 来源返回

## 6. 当前边界

仅交付上交版表格 RAG 演示链路，不扩展复杂表格清洗与正式评测平台。
