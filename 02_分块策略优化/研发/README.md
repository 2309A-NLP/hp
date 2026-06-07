# 02_分块策略优化 研发

## 核心脚本

`optimization_demo.py` — 遍历多组分块参数，对比 hit_rate 并输出结果。

## 命令行参数

| 参数 | 说明 | 示例 |
|------|------|------|
| `--pdf` | PDF 文件路径 | `招股说明书1.pdf` |

## 运行方式

```bash
python 02_分块策略优化/研发/optimization_demo.py --pdf "招股说明书1.pdf"
```

## 实验流程

1. 使用 PDFTextParser 提取 PDF 全文
2. 分别以 chunk_size=300/500/800/1000（overlap 固定 80）调用 chunk_text
3. 对每组分块结果构建 BM25Retriever 索引
4. 用 10 个硬编码问题逐一检索，统计 hit_rate
5. 将结果以 JSON 格式输出（包含 total_chunks 和 hit_rate）

## 模块依赖

- common/pdf_parser.py — PDF 文本提取
- common/text_splitter.py — chunk_text 函数
- common/retriever.py — BM25Retriever

## 输出示例

```json
{"chunk_size": 500, "overlap": 80, "total_chunks": 1234, "hit_rate": 0.0}
```
