# 07_功能评估测试 部署

## 运行方式

```bash
python 07_功能评估测试/研发/rag_eval_demo.py --pdf "招股说明书1.pdf"
```

## 前置条件

- Python 3.8+
- 依赖包：jieba、rank_bm25 等（见 requirements.txt）
- PDF 文件 `招股说明书1.pdf` 位于项目根目录
- `common/` 模块可用

## 参数说明

| 参数 | 说明 |
|------|------|
| `--pdf` | 输入的 PDF 文档路径 |

## 运行流程

1. 加载并解析 PDF 文档，进行分块
2. 建立 BM25 检索索引
3. 依次对 10 个测试问题执行检索
4. 统计 hit_count、hit_rate、avg_latency
5. 输出评估汇总报告

## 注意事项

- 当前 hit_rate 为 0，评估结果反映检索瓶颈而非管线缺陷
- Mock LLM 的 avg_latency（0.0082s）不具参考价值
- 正式评估需使用 ccf_competition.zip 标准测试集
- 建议先修复 BM25 中文分词问题后再运行评估
