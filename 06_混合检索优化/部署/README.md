# 06_混合检索优化 部署

## 运行方式

```bash
python 06_混合检索优化/研发/hybrid_retrieval_demo.py --pdf "招股说明书1.pdf"
```

## 前置条件

- Python 3.8+
- 依赖包：rank_bm25、numpy 等（见 requirements.txt）
- PDF 文件 `招股说明书1.pdf` 位于项目根目录
- `common/` 模块可用

## 参数说明

| 参数 | 说明 |
|------|------|
| `--pdf` | 输入的 PDF 文档路径 |

## 运行流程

1. 加载并解析 PDF 文档，进行分块
2. 建立 BM25 索引和向量索引
3. 执行 BM25 检索，输出 top-3
4. 执行向量检索，输出 top-3
5. RRF 融合两路结果，输出 top-3
6. Reranker 精排，输出最终 top-3

## 注意事项

- 向量模型为 Mock 实现，生产环境需替换为真实 embedding 模型
- BM25 和 Rerank 结果可能全为 0（中文分词问题）
- 纯演示用途，展示混合检索管线的完整流程
