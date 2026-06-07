# RAG 实训项目

## 项目概述

基于 PDF 文档的 RAG（检索增强生成）系统实训项目。覆盖从基础问答到表格解析、图像检索、图增强检索、性能分析等完整链路。

**核心技术栈：** Python · PyMuPDF · Milvus · BM25 · Mock LLM

## 目录结构

```
实训工单/
├── 01_PDF问答系统/        # 基础 RAG 问答
├── 02_分块策略优化/        # chunk_size/overlap 对比
├── 03_表格检索优化/        # PDF 表格解析 + Milvus
├── 04_图像检索优化/        # PDF 图片提取 + Milvus
├── 05_多轮对话优化/        # 指代消解 + 实体跟踪
├── 06_混合检索优化/        # BM25 + 向量 + RRF + Rerank
├── 07_功能评估测试/        # 10 问题命中统计
├── 12_LightRAG演示/       # 图增强检索思路演示
├── 13_性能瓶颈分析/        # 5 阶段延迟剖析
├── 14_PDF质量诊断/        # 扫描件检测 + OCR fallback
├── common/                # 共享模块（parsers, retrievers, llm_clients）
├── scripts/               # Milvus 验证脚本
├── docs/                  # 检查清单、审核表
└── webui/                 # FastAPI 展示页面
```

## 各工单验证状态

| 工单 | 目录 | 验证状态 | 关键数据 |
| --- | --- | --- | --- |
| 01 | `01_PDF问答系统/` | ✅ 已运行 | 548页, 1234 chunks, Mock LLM |
| 02 | `02_分块策略优化/` | ✅ 已运行 | 4种配置, hit_rate=0 |
| 03 | `03_表格检索优化/` | ✅ Milvus验证 | 440条, rag_ticket03_tables |
| 04 | `04_图像检索优化/` | ✅ Milvus验证 | 5701条, rag_ticket04_images |
| 05 | `05_多轮对话优化/` | ✅ 已运行 | 5轮对话, 实体切换 |
| 06 | `06_混合检索优化/` | ✅ 已运行 | BM25+向量+RRF+Rerank |
| 07 | `07_功能评估测试/` | ✅ 已运行 | 10题, hit=0,  |
| 12 | `12_LightRAG演示/` | ✅ 已运行 | 9813实体, 8670关系 |
| 13 | `13_性能瓶颈分析/` | ✅ 已运行 | 2.83s, 瓶颈=pdf_parsing(99.7%) |
| 14 | `14_PDF质量诊断/` | ✅ 已运行 | PDF质量诊断 |



## 快速开始

```powershell
# 启动 Milvus（工单03/04 需要）
docker compose -f docker-compose.milvus.yml up -d

# 运行工单01 基础问答
python 01_PDF问答系统/研发/rag_qa_demo.py --pdf "招股说明书1.pdf"

# 运行工单13 性能分析
python 13_性能瓶颈分析/研发/performance_profiler.py --pdf "招股说明书1.pdf"
```


