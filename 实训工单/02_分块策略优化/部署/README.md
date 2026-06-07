# 02_分块策略优化 部署

## 环境要求

- Python 3.10+
- pymupdf（PDF 文本提取）
- 其他依赖见 requirements.txt（如有）

## 文件结构

```
02_分块策略优化/
├── 研发/optimization_demo.py  # 主脚本
├── 设计/README.md
├── 测试/测试结果.md
└── 部署/README.md
common/                         # 共享模块
招股说明书1.pdf                 # 输入文档（548页）
```

## 启动命令

```bash
python 02_分块策略优化/研发/optimization_demo.py --pdf "招股说明书1.pdf"
```

## 注意事项

- 需先完成工单 01 的 common/ 模块部署
- 当前版本 BM25 检索存在中文分词问题，hit_rate 全部为 0，实验结果主要用于分析分块数量变化趋势
- 优化检索分词后（引入 jieba）需重新执行本实验以获取有效 hit_rate
