# RAG 实训工单项目

## 1. 项目简介

这是一个围绕 RAG 文档问答、Milvus 向量检索、PDF 表格解析、PDF 图像内容解析、Embedding 模型微调、LightRAG、低质量工业 PDF 解析修复、技术图纸与文本跨模态检索、VLM 调试与 API 并发优化整理的实训工单项目。

项目采用“重点工单交付”的组织方式：每个重点工单目录内部独立包含 `设计/研发/测试/优化/部署` 五类材料，根目录 `README.md` 负责 GitHub 首页展示与总览说明。

完整重点工单：

- 工单03：PDF 表格解析及检索优化
- 工单04：PDF 图像内容解析及检索优化
- 工单11：Embedding 模型微调
- 工单12：LightRAG 优化
- 工单14：低质量工业 PDF 解析修复
- 工单15：技术图纸与文本跨模态检索
- 工单16：视觉语言模型调试与微调
- 工单17：API 并发瓶颈与资源泄漏优化


## 2. 工单目录展示

| 工单 | 方向 | 设计 | 研发 | 测试 | 优化 | 部署 | 当前状态 |
| -- | -- | -- | -- | -- | -- | -- | -- |
| 工单03 | PDF 表格解析 + Milvus 表格检索 | [设计](./工单03_PDF表格解析及检索优化/设计/README.md) | [研发](./工单03_PDF表格解析及检索优化/研发/README.md) | [测试](./工单03_PDF表格解析及检索优化/测试/README.md) | [优化](./工单03_PDF表格解析及检索优化/优化/README.md) | [部署](./工单03_PDF表格解析及检索优化/部署/README.md) | 真实 Milvus 联调完成 + dry-run 验证 |
| 工单04 | PDF 图像抽取 + 图像文本化检索 | [设计](./工单04_PDF图像内容解析及检索优化/设计/README.md) | [研发](./工单04_PDF图像内容解析及检索优化/研发/README.md) | [测试](./工单04_PDF图像内容解析及检索优化/测试/README.md) | [优化](./工单04_PDF图像内容解析及检索优化/优化/README.md) | [部署](./工单04_PDF图像内容解析及检索优化/部署/README.md) | 真实 Milvus 联调完成 + dry-run 验证 |
| 工单11 | Embedding 数据构造与评估闭环 | [设计](./工单11_Embedding模型微调/设计/README.md) | [研发](./工单11_Embedding模型微调/研发/README.md) | [测试](./工单11_Embedding模型微调/测试/README.md) | [优化](./工单11_Embedding模型微调/优化/README.md) | [部署](./工单11_Embedding模型微调/部署/README.md) | 合成样本验证 |
| 工单12 | 轻量图结构增强检索 | [设计](./工单12_LightRAG优化/设计/README.md) | [研发](./工单12_LightRAG优化/研发/README.md) | [测试](./工单12_LightRAG优化/测试/README.md) | [优化](./工单12_LightRAG优化/优化/README.md) | [部署](./工单12_LightRAG优化/部署/README.md) | 合成样本验证 |
| 工单14 | 低质量 PDF 质量诊断与 OCR fallback 判断 | [设计](./工单14_低质量工业PDF解析修复/设计/README.md) | [研发](./工单14_低质量工业PDF解析修复/研发/README.md) | [测试](./工单14_低质量工业PDF解析修复/测试/README.md) | [优化](./工单14_低质量工业PDF解析修复/优化/README.md) | [部署](./工单14_低质量工业PDF解析修复/部署/README.md) | dry-run / 诊断验证 |
| 工单15 | 图纸区域文本化 + Milvus 检索验证 | [设计](./工单15_技术图纸与文本跨模态检索/设计/README.md) | [研发](./工单15_技术图纸与文本跨模态检索/研发/README.md) | [测试](./工单15_技术图纸与文本跨模态检索/测试/README.md) | [优化](./工单15_技术图纸与文本跨模态检索/优化/README.md) | [部署](./工单15_技术图纸与文本跨模态检索/部署/README.md) | 真实 Milvus 联调完成 + dry-run 验证 |
| 工单16 | VLM 数据转换、LoRA 配置与评估材料 | [设计](./工单16_视觉语言模型调试与微调/设计/README.md) | [研发](./工单16_视觉语言模型调试与微调/研发/README.md) | [测试](./工单16_视觉语言模型调试与微调/测试/README.md) | [优化](./工单16_视觉语言模型调试与微调/优化/README.md) | [部署](./工单16_视觉语言模型调试与微调/部署/README.md) | 合成样本验证 |
| 工单17 | FastAPI 并发接口 + Mock LLM 压测 | [设计](./工单17_API并发瓶颈与资源泄漏优化/设计/README.md) | [研发](./工单17_API并发瓶颈与资源泄漏优化/研发/README.md) | [测试](./工单17_API并发瓶颈与资源泄漏优化/测试/README.md) | [优化](./工单17_API并发瓶颈与资源泄漏优化/优化/README.md) | [部署](./工单17_API并发瓶颈与资源泄漏优化/部署/README.md) | Mock LLM 小规模压测 / 合成样本验证 |

## 3. 总体系统架构

```mermaid
flowchart LR
    U["用户"] --> D["工单 Demo / API"]
    D --> C["common/ 复用层"]
    C --> P["parsers"]
    C --> R["rag_core"]
    C --> T["retrievers"]
    T --> M["Milvus"]
    T --> L["LightRAG / Cross-modal Retriever / Reranker"]
    L --> O["LLM / Mock LLM"]
    O --> A["答案 / TopK 结果 / 来源"]
    S["scripts/"] --> D
    DOC["docs/"] --> D
    W["工单03/04/11/12/14/15/16/17"] --> D
```

说明：

- 当前仓库已真实使用或验证的向量数据库统一为 Milvus。
- 未在仓库中提供真实接入配置的 MySQL、Redis、MinIO、Nginx 不写成已接入架构组件。

## 4. RAG 核心流程

```mermaid
flowchart LR
    A["用户输入"] --> B["PDF / 图像 / 表格解析"]
    B --> C["chunk 构建"]
    C --> D["embedding"]
    D --> E["Milvus 入库 / 检索"]
    E --> F["TopK / Rerank / LightRAG / Cross-modal Retriever"]
    F --> G["Prompt 组装"]
    G --> H["LLM / Mock LLM"]
    H --> I["答案与来源返回"]
```

## 5. 重点工单能力总览

| 工单 | 功能模块 | 实现位置 | 验证方式 | 当前结果 | 当前限制 |
| -- | -- | -- | -- | -- | -- |
| 工单03 | 表格抽取、Markdown 化、表格 chunk 入库、`rag_ticket03_tables` 检索验证。 | `./工单03_PDF表格解析及检索优化/研发/` | 真实 Milvus 联调完成 + dry-run 验证 | 已完成真实 Milvus 联调；写入 8 条表格记录，TopK 结果记录在 `测试/测试结果.md`。 | 正式召回率、人工标注命中率仍待补充。 |
| 工单04 | 图像提取、图像文本 chunk 构建、`rag_ticket04_images` 检索验证。 | `./工单04_PDF图像内容解析及检索优化/研发/` | 真实 Milvus 联调完成 + dry-run 验证 | 已完成真实 Milvus 联调；写入 133 条图像相关记录，TopK 结果记录在 `测试/测试结果.md`。 | OCR 真实效果指标、图像命中率评估仍待补充。 |
| 工单11 | 样本对生成、数据集构建、脚本级评估链路。 | `./工单11_Embedding模型微调/研发/` | 合成样本验证 | 已完成脚本闭环与合成样本评估材料，尚未执行真实 GPU 训练。 | 真实训练、真实 Recall@K/MRR/nDCG 指标、Milvus 重建回归仍待补充。 |
| 工单12 | 规则抽取、图结构构建、LightRAG 样例检索、增量更新样例。 | `./工单12_LightRAG优化/研发/` | 合成样本验证 | 已完成可运行样例与说明文档，未做真实复杂问答集对比。 | 实体归一化、真实复杂问答集对比仍待补充。 |
| 工单14 | 低质量 PDF 诊断、扫描页判断、OCR fallback 判断。 | `./工单14_低质量工业PDF解析修复/研发/` | dry-run / 诊断验证 | 已完成结构化诊断输出，未接入真实 OCR 恢复效果评估。 | OCR fallback 效果、解析前后保留率统计仍待补充。 |
| 工单15 | 图文块抽取、`rag_ticket15_cross_modal` 入库、TopK 检索验证。 | `./工单15_技术图纸与文本跨模态检索/研发/` | 真实 Milvus 联调完成 + dry-run 验证 | 已完成真实 Milvus 联调；写入 133 条图文块记录，TopK 结果记录在 `测试/测试结果.md`。 | 正式跨模态 TopK 命中评估、真实视觉编码器评测仍待补充。 |
| 工单16 | 数据转换、LoRA 训练脚本模板、评估脚本。 | `./工单16_视觉语言模型调试与微调/研发/` | 合成样本验证 | 已完成脚本与合成评估材料，未执行真实 GPU 微调。 | GPU LoRA 微调、真实工业术语评估、图纸推理正确性评估仍待补充。 |
| 工单17 | 并发接口、异步队列、资源释放、20 请求 / 并发 5 压测。 | `./工单17_API并发瓶颈与资源泄漏优化/研发/` | Mock LLM 小规模压测 / 合成样本验证 | 已验证 Mock LLM 场景下 p95=0.0470s，不代表真实 LLM/Milvus 全链路压测结果。 | 真实 LLM + 真实 Milvus 大规模压测、Locust 大规模压测、长时内存曲线仍待补充。 |

## 6. 验收状态总览表

| 工单 | 验证级别 | 已验证内容 | 命令 / 文件 | 当前结果 | 未完成项 |
| -- | -- | -- | -- | -- | -- |
| 工单03 | 真实 Milvus 联调完成 | `rag_ticket03_tables` 写入与 TopK 检索 | `python scripts/run_milvus_validation.py` / `工单03_PDF表格解析及检索优化/测试/测试结果.md` | 已完成真实联调 | 正式召回率、人工标注命中率 |
| 工单04 | 真实 Milvus 联调完成 | `rag_ticket04_images` 写入与 TopK 检索 | `python scripts/run_milvus_validation.py` / `工单04_PDF图像内容解析及检索优化/测试/测试结果.md` | 已完成真实联调 | OCR 效果、图像命中率评估 |
| 工单11 | 合成样本验证 | 脚本闭环与评估材料 | `工单11_Embedding模型微调/测试/测试结果.md` | 脚本可运行 | 真实 GPU 训练与评估 |
| 工单12 | 合成样本验证 | 样本文本 LightRAG 演示 | `工单12_LightRAG优化/测试/测试结果.md` | 样例可运行 | 真实复杂问答集对比 |
| 工单14 | dry-run / 诊断验证 | 质量检测与 OCR fallback 判断 | `工单14_低质量工业PDF解析修复/测试/测试结果.md` | 诊断链路可运行 | OCR 恢复效果统计 |
| 工单15 | 真实 Milvus 联调完成 | `rag_ticket15_cross_modal` 写入与 TopK 检索 | `python scripts/run_milvus_validation.py` / `工单15_技术图纸与文本跨模态检索/测试/测试结果.md` | 已完成真实联调 | 正式跨模态 TopK 命中评估 |
| 工单16 | 合成样本验证 | 数据转换、LoRA 配置、评估脚本 | `工单16_视觉语言模型调试与微调/测试/测试结果.md` | 脚本可运行 | GPU 微调与真实评估 |
| 工单17 | Mock LLM 小规模压测 | 并发 5 / 请求 20 / p95=0.0470s | `工单17_API并发瓶颈与资源泄漏优化/测试/测试结果.md` | 已完成 Mock 压测 | 非真实 LLM/Milvus 全链路压测 |

补充说明：

- 工单03、工单04、工单15 已完成真实 Milvus 联调，相关 collection、写入条数和 TopK 结果以各自 `测试/测试结果.md` 为准。
- 工单17 当前是 Mock LLM 小规模压测，不是现实 LLM/Milvus 全链路压测。
- 工单11、工单16 当前仅完成合成样本或脚本级验证，真实 GPU 训练结果待补充。

## 7. 五类材料说明

### 7.1 设计材料

每个重点工单的 `设计/` 目录包含：

- `README.md`
- `需求分析.md`
- `技术方案.md`
- `流程图.md`

### 7.2 研发材料

每个重点工单的 `研发/` 目录包含：

- `README.md`
- 核心代码
- `changed_files.md`
- `core_logic.md`

### 7.3 测试材料

每个重点工单的 `测试/` 目录包含：

- `README.md`
- `测试说明.md`
- `测试用例.md`
- `测试结果.md`
- `截图说明.md`
- `截图/`

### 7.4 优化材料

每个重点工单的 `优化/` 目录包含：

- `README.md`
- `优化说明.md`
- `优化前后对比.md`
- `当前限制.md`

### 7.5 部署材料

每个重点工单的 `部署/` 目录包含：

- `README.md`
- `requirements.txt`
- `deploy.sh`
- `部署文档.md`

重点工单材料链接如下：

### 工单03

- 设计：[`README.md`](./工单03_PDF表格解析及检索优化/设计/README.md) / [`需求分析.md`](./工单03_PDF表格解析及检索优化/设计/需求分析.md) / [`技术方案.md`](./工单03_PDF表格解析及检索优化/设计/技术方案.md) / [`流程图.md`](./工单03_PDF表格解析及检索优化/设计/流程图.md)
- 研发：[`README.md`](./工单03_PDF表格解析及检索优化/研发/README.md) / [`changed_files.md`](./工单03_PDF表格解析及检索优化/研发/changed_files.md) / [`core_logic.md`](./工单03_PDF表格解析及检索优化/研发/core_logic.md)
- 测试：[`README.md`](./工单03_PDF表格解析及检索优化/测试/README.md) / [`测试说明.md`](./工单03_PDF表格解析及检索优化/测试/测试说明.md) / [`测试用例.md`](./工单03_PDF表格解析及检索优化/测试/测试用例.md) / [`测试结果.md`](./工单03_PDF表格解析及检索优化/测试/测试结果.md) / [`截图说明.md`](./工单03_PDF表格解析及检索优化/测试/截图说明.md)
- 优化：[`README.md`](./工单03_PDF表格解析及检索优化/优化/README.md) / [`优化说明.md`](./工单03_PDF表格解析及检索优化/优化/优化说明.md) / [`优化前后对比.md`](./工单03_PDF表格解析及检索优化/优化/优化前后对比.md) / [`当前限制.md`](./工单03_PDF表格解析及检索优化/优化/当前限制.md)
- 部署：[`README.md`](./工单03_PDF表格解析及检索优化/部署/README.md) / [`requirements.txt`](./工单03_PDF表格解析及检索优化/部署/requirements.txt) / [`deploy.sh`](./工单03_PDF表格解析及检索优化/部署/deploy.sh) / [`部署文档.md`](./工单03_PDF表格解析及检索优化/部署/部署文档.md)

### 工单04

- 设计：[`README.md`](./工单04_PDF图像内容解析及检索优化/设计/README.md) / [`需求分析.md`](./工单04_PDF图像内容解析及检索优化/设计/需求分析.md) / [`技术方案.md`](./工单04_PDF图像内容解析及检索优化/设计/技术方案.md) / [`流程图.md`](./工单04_PDF图像内容解析及检索优化/设计/流程图.md)
- 研发：[`README.md`](./工单04_PDF图像内容解析及检索优化/研发/README.md) / [`changed_files.md`](./工单04_PDF图像内容解析及检索优化/研发/changed_files.md) / [`core_logic.md`](./工单04_PDF图像内容解析及检索优化/研发/core_logic.md)
- 测试：[`README.md`](./工单04_PDF图像内容解析及检索优化/测试/README.md) / [`测试说明.md`](./工单04_PDF图像内容解析及检索优化/测试/测试说明.md) / [`测试用例.md`](./工单04_PDF图像内容解析及检索优化/测试/测试用例.md) / [`测试结果.md`](./工单04_PDF图像内容解析及检索优化/测试/测试结果.md) / [`截图说明.md`](./工单04_PDF图像内容解析及检索优化/测试/截图说明.md)
- 优化：[`README.md`](./工单04_PDF图像内容解析及检索优化/优化/README.md) / [`优化说明.md`](./工单04_PDF图像内容解析及检索优化/优化/优化说明.md) / [`优化前后对比.md`](./工单04_PDF图像内容解析及检索优化/优化/优化前后对比.md) / [`当前限制.md`](./工单04_PDF图像内容解析及检索优化/优化/当前限制.md)
- 部署：[`README.md`](./工单04_PDF图像内容解析及检索优化/部署/README.md) / [`requirements.txt`](./工单04_PDF图像内容解析及检索优化/部署/requirements.txt) / [`deploy.sh`](./工单04_PDF图像内容解析及检索优化/部署/deploy.sh) / [`部署文档.md`](./工单04_PDF图像内容解析及检索优化/部署/部署文档.md)

### 工单11

- 设计：[`README.md`](./工单11_Embedding模型微调/设计/README.md) / [`需求分析.md`](./工单11_Embedding模型微调/设计/需求分析.md) / [`技术方案.md`](./工单11_Embedding模型微调/设计/技术方案.md) / [`流程图.md`](./工单11_Embedding模型微调/设计/流程图.md)
- 研发：[`README.md`](./工单11_Embedding模型微调/研发/README.md) / [`changed_files.md`](./工单11_Embedding模型微调/研发/changed_files.md) / [`core_logic.md`](./工单11_Embedding模型微调/研发/core_logic.md)
- 测试：[`README.md`](./工单11_Embedding模型微调/测试/README.md) / [`测试说明.md`](./工单11_Embedding模型微调/测试/测试说明.md) / [`测试用例.md`](./工单11_Embedding模型微调/测试/测试用例.md) / [`测试结果.md`](./工单11_Embedding模型微调/测试/测试结果.md) / [`截图说明.md`](./工单11_Embedding模型微调/测试/截图说明.md)
- 优化：[`README.md`](./工单11_Embedding模型微调/优化/README.md) / [`优化说明.md`](./工单11_Embedding模型微调/优化/优化说明.md) / [`优化前后对比.md`](./工单11_Embedding模型微调/优化/优化前后对比.md) / [`当前限制.md`](./工单11_Embedding模型微调/优化/当前限制.md)
- 部署：[`README.md`](./工单11_Embedding模型微调/部署/README.md) / [`requirements.txt`](./工单11_Embedding模型微调/部署/requirements.txt) / [`deploy.sh`](./工单11_Embedding模型微调/部署/deploy.sh) / [`部署文档.md`](./工单11_Embedding模型微调/部署/部署文档.md)

### 工单12

- 设计：[`README.md`](./工单12_LightRAG优化/设计/README.md) / [`需求分析.md`](./工单12_LightRAG优化/设计/需求分析.md) / [`技术方案.md`](./工单12_LightRAG优化/设计/技术方案.md) / [`流程图.md`](./工单12_LightRAG优化/设计/流程图.md)
- 研发：[`README.md`](./工单12_LightRAG优化/研发/README.md) / [`changed_files.md`](./工单12_LightRAG优化/研发/changed_files.md) / [`core_logic.md`](./工单12_LightRAG优化/研发/core_logic.md)
- 测试：[`README.md`](./工单12_LightRAG优化/测试/README.md) / [`测试说明.md`](./工单12_LightRAG优化/测试/测试说明.md) / [`测试用例.md`](./工单12_LightRAG优化/测试/测试用例.md) / [`测试结果.md`](./工单12_LightRAG优化/测试/测试结果.md) / [`截图说明.md`](./工单12_LightRAG优化/测试/截图说明.md)
- 优化：[`README.md`](./工单12_LightRAG优化/优化/README.md) / [`优化说明.md`](./工单12_LightRAG优化/优化/优化说明.md) / [`优化前后对比.md`](./工单12_LightRAG优化/优化/优化前后对比.md) / [`当前限制.md`](./工单12_LightRAG优化/优化/当前限制.md)
- 部署：[`README.md`](./工单12_LightRAG优化/部署/README.md) / [`requirements.txt`](./工单12_LightRAG优化/部署/requirements.txt) / [`deploy.sh`](./工单12_LightRAG优化/部署/deploy.sh) / [`部署文档.md`](./工单12_LightRAG优化/部署/部署文档.md)

### 工单14

- 设计：[`README.md`](./工单14_低质量工业PDF解析修复/设计/README.md) / [`需求分析.md`](./工单14_低质量工业PDF解析修复/设计/需求分析.md) / [`技术方案.md`](./工单14_低质量工业PDF解析修复/设计/技术方案.md) / [`流程图.md`](./工单14_低质量工业PDF解析修复/设计/流程图.md)
- 研发：[`README.md`](./工单14_低质量工业PDF解析修复/研发/README.md) / [`changed_files.md`](./工单14_低质量工业PDF解析修复/研发/changed_files.md) / [`core_logic.md`](./工单14_低质量工业PDF解析修复/研发/core_logic.md)
- 测试：[`README.md`](./工单14_低质量工业PDF解析修复/测试/README.md) / [`测试说明.md`](./工单14_低质量工业PDF解析修复/测试/测试说明.md) / [`测试用例.md`](./工单14_低质量工业PDF解析修复/测试/测试用例.md) / [`测试结果.md`](./工单14_低质量工业PDF解析修复/测试/测试结果.md) / [`截图说明.md`](./工单14_低质量工业PDF解析修复/测试/截图说明.md)
- 优化：[`README.md`](./工单14_低质量工业PDF解析修复/优化/README.md) / [`优化说明.md`](./工单14_低质量工业PDF解析修复/优化/优化说明.md) / [`优化前后对比.md`](./工单14_低质量工业PDF解析修复/优化/优化前后对比.md) / [`当前限制.md`](./工单14_低质量工业PDF解析修复/优化/当前限制.md)
- 部署：[`README.md`](./工单14_低质量工业PDF解析修复/部署/README.md) / [`requirements.txt`](./工单14_低质量工业PDF解析修复/部署/requirements.txt) / [`deploy.sh`](./工单14_低质量工业PDF解析修复/部署/deploy.sh) / [`部署文档.md`](./工单14_低质量工业PDF解析修复/部署/部署文档.md)

### 工单15

- 设计：[`README.md`](./工单15_技术图纸与文本跨模态检索/设计/README.md) / [`需求分析.md`](./工单15_技术图纸与文本跨模态检索/设计/需求分析.md) / [`技术方案.md`](./工单15_技术图纸与文本跨模态检索/设计/技术方案.md) / [`流程图.md`](./工单15_技术图纸与文本跨模态检索/设计/流程图.md)
- 研发：[`README.md`](./工单15_技术图纸与文本跨模态检索/研发/README.md) / [`changed_files.md`](./工单15_技术图纸与文本跨模态检索/研发/changed_files.md) / [`core_logic.md`](./工单15_技术图纸与文本跨模态检索/研发/core_logic.md)
- 测试：[`README.md`](./工单15_技术图纸与文本跨模态检索/测试/README.md) / [`测试说明.md`](./工单15_技术图纸与文本跨模态检索/测试/测试说明.md) / [`测试用例.md`](./工单15_技术图纸与文本跨模态检索/测试/测试用例.md) / [`测试结果.md`](./工单15_技术图纸与文本跨模态检索/测试/测试结果.md) / [`截图说明.md`](./工单15_技术图纸与文本跨模态检索/测试/截图说明.md)
- 优化：[`README.md`](./工单15_技术图纸与文本跨模态检索/优化/README.md) / [`优化说明.md`](./工单15_技术图纸与文本跨模态检索/优化/优化说明.md) / [`优化前后对比.md`](./工单15_技术图纸与文本跨模态检索/优化/优化前后对比.md) / [`当前限制.md`](./工单15_技术图纸与文本跨模态检索/优化/当前限制.md)
- 部署：[`README.md`](./工单15_技术图纸与文本跨模态检索/部署/README.md) / [`requirements.txt`](./工单15_技术图纸与文本跨模态检索/部署/requirements.txt) / [`deploy.sh`](./工单15_技术图纸与文本跨模态检索/部署/deploy.sh) / [`部署文档.md`](./工单15_技术图纸与文本跨模态检索/部署/部署文档.md)

### 工单16

- 设计：[`README.md`](./工单16_视觉语言模型调试与微调/设计/README.md) / [`需求分析.md`](./工单16_视觉语言模型调试与微调/设计/需求分析.md) / [`技术方案.md`](./工单16_视觉语言模型调试与微调/设计/技术方案.md) / [`流程图.md`](./工单16_视觉语言模型调试与微调/设计/流程图.md)
- 研发：[`README.md`](./工单16_视觉语言模型调试与微调/研发/README.md) / [`changed_files.md`](./工单16_视觉语言模型调试与微调/研发/changed_files.md) / [`core_logic.md`](./工单16_视觉语言模型调试与微调/研发/core_logic.md)
- 测试：[`README.md`](./工单16_视觉语言模型调试与微调/测试/README.md) / [`测试说明.md`](./工单16_视觉语言模型调试与微调/测试/测试说明.md) / [`测试用例.md`](./工单16_视觉语言模型调试与微调/测试/测试用例.md) / [`测试结果.md`](./工单16_视觉语言模型调试与微调/测试/测试结果.md) / [`截图说明.md`](./工单16_视觉语言模型调试与微调/测试/截图说明.md)
- 优化：[`README.md`](./工单16_视觉语言模型调试与微调/优化/README.md) / [`优化说明.md`](./工单16_视觉语言模型调试与微调/优化/优化说明.md) / [`优化前后对比.md`](./工单16_视觉语言模型调试与微调/优化/优化前后对比.md) / [`当前限制.md`](./工单16_视觉语言模型调试与微调/优化/当前限制.md)
- 部署：[`README.md`](./工单16_视觉语言模型调试与微调/部署/README.md) / [`requirements.txt`](./工单16_视觉语言模型调试与微调/部署/requirements.txt) / [`deploy.sh`](./工单16_视觉语言模型调试与微调/部署/deploy.sh) / [`部署文档.md`](./工单16_视觉语言模型调试与微调/部署/部署文档.md)

### 工单17

- 设计：[`README.md`](./工单17_API并发瓶颈与资源泄漏优化/设计/README.md) / [`需求分析.md`](./工单17_API并发瓶颈与资源泄漏优化/设计/需求分析.md) / [`技术方案.md`](./工单17_API并发瓶颈与资源泄漏优化/设计/技术方案.md) / [`流程图.md`](./工单17_API并发瓶颈与资源泄漏优化/设计/流程图.md)
- 研发：[`README.md`](./工单17_API并发瓶颈与资源泄漏优化/研发/README.md) / [`changed_files.md`](./工单17_API并发瓶颈与资源泄漏优化/研发/changed_files.md) / [`core_logic.md`](./工单17_API并发瓶颈与资源泄漏优化/研发/core_logic.md)
- 测试：[`README.md`](./工单17_API并发瓶颈与资源泄漏优化/测试/README.md) / [`测试说明.md`](./工单17_API并发瓶颈与资源泄漏优化/测试/测试说明.md) / [`测试用例.md`](./工单17_API并发瓶颈与资源泄漏优化/测试/测试用例.md) / [`测试结果.md`](./工单17_API并发瓶颈与资源泄漏优化/测试/测试结果.md) / [`截图说明.md`](./工单17_API并发瓶颈与资源泄漏优化/测试/截图说明.md)
- 优化：[`README.md`](./工单17_API并发瓶颈与资源泄漏优化/优化/README.md) / [`优化说明.md`](./工单17_API并发瓶颈与资源泄漏优化/优化/优化说明.md) / [`优化前后对比.md`](./工单17_API并发瓶颈与资源泄漏优化/优化/优化前后对比.md) / [`当前限制.md`](./工单17_API并发瓶颈与资源泄漏优化/优化/当前限制.md)
- 部署：[`README.md`](./工单17_API并发瓶颈与资源泄漏优化/部署/README.md) / [`requirements.txt`](./工单17_API并发瓶颈与资源泄漏优化/部署/requirements.txt) / [`deploy.sh`](./工单17_API并发瓶颈与资源泄漏优化/部署/deploy.sh) / [`部署文档.md`](./工单17_API并发瓶颈与资源泄漏优化/部署/部署文档.md)

## 8. 测试与验收命令

当前仓库中已经真实存在并已运行过的命令：

```bash
python scripts/run_milvus_validation.py
python -m compileall .
```

当前仓库中已经真实存在、但运行时需要额外服务或输入文件的命令：

```bash
python -m uvicorn 工单17_API并发瓶颈与资源泄漏优化.研发.app:app --host 127.0.0.1 --port 18080
python 工单17_API并发瓶颈与资源泄漏优化/研发/load_test.py --url http://127.0.0.1:18080/ask --requests 20 --concurrency 5
python 工单03_PDF表格解析及检索优化/研发/table_rag_demo.py --pdf <pdf路径> --collection rag_ticket03_tables
python 工单04_PDF图像内容解析及检索优化/研发/image_rag_demo.py --pdf <pdf路径> --collection rag_ticket04_images
python 工单15_技术图纸与文本跨模态检索/研发/cross_modal_demo.py --pdf <pdf路径> --collection rag_ticket15_cross_modal
```

若后续补充新的评测脚本或训练脚本，应基于真实存在的文件再追加到本节。

## 9. 本地启动与 Milvus 联调

- 先启动 Docker Desktop。
- 在项目根目录执行：`docker compose -f docker-compose.milvus.yml up -d`
- 当前真实联调地址：`http://127.0.0.1:19530`
- 联调验证命令：`python scripts/run_milvus_validation.py`
- 结果查看位置：
  - [`工单03/测试结果`](./工单03_PDF表格解析及检索优化/测试/测试结果.md)
  - [`工单04/测试结果`](./工单04_PDF图像内容解析及检索优化/测试/测试结果.md)
  - [`工单15/测试结果`](./工单15_技术图纸与文本跨模态检索/测试/测试结果.md)

## 10. 截图证据

> 本项目只将人工截取的终端、文件结构、Markdown 预览、测试结果截图作为正式截图证据。  
> 脚本生成的展示图不作为正式截图，仅可作为辅助运行证据。

| 截图 | 证明内容 | 状态 |
| --- | --- | --- |
| `docs/screenshots/00_project_structure.png` | 项目目录结构 | 已补充 |
| `docs/screenshots/01_readme_overview.png` | README 验收状态总览 | 已补充 |
| `docs/screenshots/02_milvus_docker_ps.png` | Milvus 容器运行状态 | 已补充 |
| `docs/screenshots/03_milvus_validation_success.png` | Milvus 验证脚本运行成功 | 已补充 |
| `docs/screenshots/04_ticket03_topk_result.png` | 工单03 TopK 检索结果 | 已补充 |
| `docs/screenshots/05_ticket04_topk_result.png` | 工单04 TopK 检索结果 | 已补充 |
| `docs/screenshots/06_ticket15_topk_result.png` | 工单15 TopK 检索结果 | 已补充 |
| `docs/screenshots/07_ticket17_load_test_p95.png` | 工单17 Mock LLM 压测结果 | 已补充 |
| `docs/screenshots/08_compileall_success.png` | compileall 语法检查通过 | 已补充 |

补充说明：
`docs/screenshots/02_milvus_docker_ps.png` 中若出现 `etcd`、`minio`，它们是 Milvus Standalone 的依赖组件；若出现 `mysql`、`redis` 等同机其他容器，只能证明本机 Docker 环境中存在这些服务，不代表本项目业务链路已完整接入。

`docs/generated_evidence/` 为基于真实命令输出生成的辅助证据图，不作为正式运行截图。

## 11. 当前限制

- OCR 真实识别效果待补充。
- VLM GPU 微调指标待补充。
- 大规模压测数据待补充。
- 工单17 当前仅为 Mock LLM 小规模压测，不是现实 RAG 全链路压测。

