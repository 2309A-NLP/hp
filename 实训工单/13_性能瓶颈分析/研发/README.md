# 工单13 性能瓶颈分析 - 研发说明

## 核心脚本

`performance_profiler.py` — RAG 管线延迟剖析器。

## 实现方式

- 使用 `profile_latency` 上下文管理器包裹每个阶段，自动计时。
- 5 个阶段依次为：pdf_parsing、chunking、query_rewrite、retrieval、llm_generation。
- LLM 阶段使用 Mock 实现，避免真实推理延迟干扰剖析结果。

## 运行命令

```bash
python 13_性能瓶颈分析/研发/performance_profiler.py --pdf "招股说明书1.pdf"
```

## 当前限制

- 使用 Mock LLM，不反映真实 LLM 推理耗时。
- 检索阶段未连接真实 Milvus，无法体现网络延迟。
