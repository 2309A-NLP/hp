# 01_PDF问答系统 部署

## 环境要求

- Python 3.10+
- pymupdf（PDF 文本提取）
- 其他依赖见 requirements.txt（如有）

## 文件结构

```
01_PDF问答系统/
├── 研发/rag_qa_demo.py      # 主脚本
├── 设计/README.md
├── 测试/测试结果.md
└── 部署/README.md
common/                        # 共享模块（retriever, llm_client 等）
招股说明书1.pdf                # 输入文档（548页）
```

## 启动命令

```bash
python 01_PDF问答系统/研发/rag_qa_demo.py --pdf "招股说明书1.pdf"
```

如需保存结果到文件：

```bash
python 01_PDF问答系统/研发/rag_qa_demo.py --pdf "招股说明书1.pdf" --output result.json
```

## 注意事项

- 首次运行 pymupdf 需确认已安装：`pip install pymupdf`
- 当前版本使用 MockLLMClient，不消耗 API 额度
- BM25 检索对中文存在已知问题（见优化/README.md），检索得分可能为 0
