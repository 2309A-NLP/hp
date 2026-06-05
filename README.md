# RAG 实训工单项目

## 项目简介

本项目按“真实上交版”收口，围绕 PDF 表格解析、PDF 图像解析、LightRAG 思路演示、低质量工业 PDF 诊断、图文块检索、VLM 脚本验证、FastAPI 并发压测等能力，保留真实代码、真实测试结果和真实截图，不把无证据内容写成已完成。

## 本周交付范围

- 本周重点完成：工单03、工单04、工单12
- 优先推进并保留测试证据：工单03、工单04、工单12、工单14、工单15、工单16、工单17

## 非重点工单说明

- 工单08、工单09 本次不做重实现，由工单12 LightRAG 覆盖图结构增强方向。

## 工单目录展示

| 工单 | 目录 | 当前口径 |
| --- | --- | --- |
| 工单03 | `工单03_PDF表格解析及检索优化/` | 表格解析、Milvus 入库、TopK 检索 |
| 工单04 | `工单04_PDF图像内容解析及检索优化/` | 图片提取、图像块构建、Milvus 入库、TopK 检索 |
| 工单12 | `工单12_LightRAG优化/` | LightRAG 思路演示、规则抽取、图结构样例 |
| 工单14 | `工单14_低质量工业PDF解析修复/` | PDF 质量检测、扫描页判断、OCR fallback 判断 |
| 工单15 | `工单15_技术图纸与文本跨模态检索/` | 图文块文本化、Milvus 入库、TopK 检索 |
| 工单16 | `工单16_视觉语言模型调试与微调/` | IMDR 转 JSONL、LoRA 训练脚本模板、评估脚本 |
| 工单17 | `工单17_API并发瓶颈与资源泄漏优化/` | FastAPI 服务、并发控制、Mock LLM 压测 |

## 总体架构

```mermaid
flowchart LR
    A["PDF / 图像 / 图文块"] --> B["common/parsers"]
    B --> C["chunk / 结构化记录"]
    C --> D["Mock 向量 / Milvus"]
    D --> E["TopK 检索 / LightRAG / Cross-modal"]
    E --> F["测试结果.md / 工单对照审核表 / docs/screenshots"]
```

## 工单能力总览

| 工单 | 当前实现 | 当前状态 |
| --- | --- | --- |
| 工单03 | 表格抽取、Markdown 化、`rag_ticket03_tables` 入库、TopK 检索 | 已完成真实业务 PDF 验证和 sample-mode 链路验证 |
| 工单04 | 图片提取、图像块文本化、`rag_ticket04_images` 入库、TopK 检索 | 已完成真实业务 PDF 验证和 sample-mode 链路验证；OCR/VLM 待补 |
| 工单12 | 实体抽取、关系抽取、图结构构建、普通 RAG 对比、增量更新样例 | 思路演示完成，属于样例验证 |
| 工单14 | PDF 质量检测、扫描页判断、OCR fallback 判断 | 已完成真实附件诊断；真实 OCR 修复待补 |
| 工单15 | 图文块文本化、`rag_ticket15_cross_modal` 入库、TopK 检索 | 已完成真实业务 PDF 验证和 sample-mode 链路验证；真实视觉编码器待补 |
| 工单16 | IMDR 转 JSONL、LoRA 训练脚本模板、`eval_vlm.py` | 合成样本验证；真实 GPU 微调待补 |
| 工单17 | FastAPI 服务、并发控制、压测脚本 | Mock LLM 小规模压测完成，不代表真实全链路压测 |

## 验收状态总览

| 工单 | 验证级别 | 当前可宣称范围 | 不可夸大内容 |
| --- | --- | --- | --- |
| 工单03 | 正式业务 PDF 验证 + sample-mode 链路验证 | 真实招股说明书表格解析与 Milvus 检索链路已跑通 | 不能写成最终人工验收已签收 |
| 工单04 | 正式业务 PDF 验证 + sample-mode 链路验证 | 真实招股说明书图片提取、图像块构建、Milvus 检索已跑通 | 不能写成 OCR/VLM 图像理解已完成 |
| 工单12 | 样例验证 | LightRAG 思路演示、图结构样例、增量更新样例 | 不能写成完整 LightRAG 已完成 |
| 工单14 | dry-run / 真实附件诊断验证 | PDF 质量检测和 OCR fallback 判断已验证 | 不能写成真实 OCR 修复效果已完成 |
| 工单15 | 正式业务 PDF 验证 + sample-mode 链路验证 | 文本化图文块检索链路已跑通 | 不能写成真实跨模态检索完成 |
| 工单16 | 合成样本验证 | 数据转换和评估脚本已跑通 | 不能写成真实 VLM GPU 微调完成 |
| 工单17 | 真实服务运行 + Mock LLM 小规模压测 | FastAPI 服务和小规模压测结果已验证 | 不能写成真实 LLM/Milvus 全链路压测 |

## 工单对齐说明

- 不允许把工单 PDF 当业务 PDF。
- 不允许把 sample-mode 写成正式业务验收。
- 不允许把 Mock LLM 压测写成真实 LLM/Milvus 全链路压测。
- 不允许把 OCR、VLM、CLIP、GPU 微调写成已经完成，除非有真实运行结果和真实截图。
- 工单03、工单04、工单15 的 `run_milvus_validation.py` 现已支持：
  - `--sample-mode`
  - `--prospectus1 <招股说明书1.pdf> --prospectus2 <招股说明书2.pdf>`

## 测试与验收命令

```powershell
python -m compileall .
python scripts/run_milvus_validation.py --sample-mode
python scripts/run_milvus_validation.py --prospectus1 <招股说明书1.pdf> --prospectus2 <招股说明书2.pdf>
python 工单12_LightRAG优化/研发/lightrag_demo.py --document <pdf或文本> --query <query>
python 工单14_低质量工业PDF解析修复/研发/industrial_pdf_repair_demo.py --pdf <pdf路径>
python 工单16_视觉语言模型调试与微调/研发/eval_vlm.py --predictions <preds.jsonl> --labels <labels.jsonl>
python 工单17_API并发瓶颈与资源泄漏优化/研发/load_test.py --url http://127.0.0.1:18080/ask --requests 20 --concurrency 5
```

## Milvus 联调说明

- 启动方式：`docker compose -f docker-compose.milvus.yml up -d`
- 默认联调地址：`http://127.0.0.1:19530`
- sample-mode 只验证 Milvus 链路，不代表正式工单业务 PDF 验收。
- 当前 03/04/15 的正式问题均对应武汉力源信息技术股份有限公司，主业务文档使用《招股说明书2.pdf》。

## 截图证据

- `docs/screenshots/` 只保留真实人工截图。
- 截图来源限定为：VS Code、文件资源管理器、PowerShell / Windows Terminal、Markdown Preview、浏览器 WebUI、真实运行命令输出。
- 当前计划保留的正式截图文件：
  - `00_project_structure.png`
  - `01_readme_overview.png`
  - `02_milvus_docker_ps.png`
  - `03_milvus_validation_success.png`
  - `04_ticket03_topk_result.png`
  - `05_ticket04_topk_result.png`
  - `06_ticket12_lightrag_demo.png`
  - `07_ticket14_pdf_quality.png`
  - `08_ticket15_cross_modal_topk.png`
  - `09_ticket16_vlm_eval.png`
  - `10_ticket17_load_test_p95.png`
  - `11_compileall_success.png`

## 当前限制

- 工单03、工单04、工单15 的真实截图和人工复核仍需结合正式业务问题继续补充。
- 工单12 当前是规则抽取和样例演示，不是完整知识图谱系统。
- 工单14 当前没有真实 OCR 修复结果，只完成质量诊断与 fallback 判断。
- 工单16 当前没有真实 GPU 微调结果。
- 工单17 当前没有真实 LLM / 真实 Milvus 全链路压测结果。
