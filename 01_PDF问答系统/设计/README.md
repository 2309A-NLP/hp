# 01_PDF问答系统 设计

## 目标

基于《招股说明书1.pdf》（548页，武汉兴图新科企业资料）搭建基础 RAG 管线，完成 10 个固定问题的自动问答。

## RAG 管线架构

```
PDFTextParser → chunk_text(size=500, overlap=80) → BM25Retriever → MockLLMClient → answer_with_context
```

## 各环节说明

1. **PDFTextParser**：使用 pymupdf 提取 548 页全文文本，按页拼接为连续字符串。
2. **chunk_text(500, 80)**：以 500 字符为窗口、80 字符重叠进行滑动分块，产出约 1234 个文本块。
3. **BM25Retriever**：对所有文本块建立 BM25 索引，接收用户 query 检索 Top-K 相关片段。
4. **MockLLMClient**：不调用真实大模型，直接返回占位回答，用于验证管线连通性。
5. **answer_with_context**：将检索结果拼接为 prompt，传入 LLM 生成最终回答。

## 输入输出

- **输入**：招股说明书1.pdf（548 页）
- **输出**：10 个问题的回答结果（JSON / 终端打印）

## 依赖模块

- common/pdf_parser.py — PDF 文本提取
- common/text_splitter.py — 分块函数 chunk_text
- common/retriever.py — BM25Retriever 实现
- common/llm_client.py — MockLLMClient
