# 工单13 性能瓶颈分析 - 部署说明

## 环境要求

- Python 3.11+
- 依赖包：见 `requirements.txt`

## 运行命令

```bash
python 13_性能瓶颈分析/研发/performance_profiler.py --pdf "招股说明书1.pdf"
```

## 输出说明

运行后将输出各阶段延迟数据和瓶颈分析报告。
可替换 `--pdf` 参数为其他 PDF 文件进行对比分析。

## 当前说明

- 使用 Mock LLM，不涉及真实模型推理。
- 不依赖 Milvus，纯本地运行。
