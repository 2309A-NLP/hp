# 01_PDF问答系统 研发

## 核心脚本

`rag_qa_demo.py` — 单文件完成 PDF 解析、分块、检索、问答全流程。

## 命令行参数

| 参数 | 说明 | 示例 |
|------|------|------|
| `--pdf` | PDF 文件路径 | `招股说明书1.pdf` |
| `--output` | 回答结果输出路径（可选） | `result.json` |

## 运行方式

```bash
python 01_PDF问答系统/研发/rag_qa_demo.py --pdf "招股说明书1.pdf"
```

## 模块依赖

- `common/pdf_parser.py` — PDFTextParser，基于 pymupdf
- `common/text_splitter.py` — chunk_text(text, chunk_size, overlap)
- `common/retriever.py` — BM25Retriever，build_index + retrieve
- `common/llm_client.py` — MockLLMClient，返回占位回答

## 10 个硬编码问题

围绕武汉兴图新科的企业信息设计，涵盖：主营业务、核心技术、募集资金用途、竞争优势、财务概况、行业地位、客户结构、研发情况、风险因素、发展战略等维度。问题列表直接写在脚本的 `QUESTIONS` 常量中。

## 输出格式

终端打印每个问题的检索片段和 LLM 回答，`--output` 指定时同时写入 JSON 文件。
