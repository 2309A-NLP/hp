from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

FORMAL_SCREENSHOTS: list[tuple[str, str]] = [
    ("00_project_structure.png", "项目目录结构"),
    ("01_readme_overview.png", "README 验收状态总览"),
    ("02_milvus_docker_ps.png", "Milvus 容器运行状态"),
    ("03_milvus_validation_success.png", "Milvus 验证脚本运行成功"),
    ("04_ticket03_topk_result.png", "工单03 TopK 检索结果"),
    ("05_ticket04_topk_result.png", "工单04 TopK 检索结果"),
    ("06_ticket15_topk_result.png", "工单15 TopK 检索结果"),
    ("07_ticket17_load_test_p95.png", "工单17 Mock LLM 压测结果"),
    ("08_compileall_success.png", "compileall 语法检查通过"),
]

EXPECTED_TICKET_SCREENSHOTS: dict[str, list[str]] = {
    "工单03_PDF表格解析及检索优化": ["ticket03_topk_result.png"],
    "工单04_PDF图像内容解析及检索优化": ["ticket04_topk_result.png"],
    "工单15_技术图纸与文本跨模态检索": ["ticket15_topk_result.png"],
    "工单17_API并发瓶颈与资源泄漏优化": ["ticket17_load_test_p95.png"],
}


@dataclass(frozen=True)
class TicketMeta:
    key: str
    name: str
    short: str
    direction: str
    goal: str
    dev_files: list[str]
    run_commands: list[str]
    test_level: str
    validated_content: str
    current_result: str
    limitations: str
    data_flow: str
    design_boundary: str
    optimize_points: list[tuple[str, str, str, str, str]]
    screenshot_completed: list[tuple[str, str, str]]
    screenshot_pending: list[tuple[str, str, str, str]]
    deploy_requires_milvus: bool
    deploy_notes: list[str]


TICKETS: list[TicketMeta] = [
    TicketMeta(
        key="工单03_PDF表格解析及检索优化",
        name="工单03",
        short="PDF表格解析及检索优化",
        direction="PDF 表格解析 + Milvus 表格检索",
        goal="实现 PDF 表格抽取、Markdown 化、表格 chunk 构建、Milvus 入库与 TopK 检索返回。",
        dev_files=["table_rag_pipeline.py", "table_rag_demo.py", "changed_files.md", "core_logic.md"],
        run_commands=[
            "docker compose -f docker-compose.milvus.yml up -d",
            "python scripts/run_milvus_validation.py",
            "python 工单03_PDF表格解析及检索优化/研发/table_rag_demo.py --pdf <pdf路径> --collection rag_ticket03_tables",
        ],
        test_level="真实 Milvus 联调完成 + dry-run 验证",
        validated_content="表格抽取、Markdown 化、表格 chunk 入库、`rag_ticket03_tables` 检索验证。",
        current_result="已完成真实 Milvus 联调；写入 8 条表格记录，TopK 结果记录在 `测试/测试结果.md`。",
        limitations="正式召回率、人工标注命中率仍待补充。",
        data_flow="PDF -> 表格抽取 -> Markdown -> chunk -> embedding -> Milvus -> TopK -> 来源返回",
        design_boundary="仅交付上交版表格 RAG 演示链路，不扩展复杂表格清洗与正式评测平台。",
        optimize_points=[
            ("表格结构化", "原始 PDF 表格不可直接检索", "统一转 Markdown 再切 chunk", "common/parsers/table_parser.py", "dry-run + 真实 Milvus 联调"),
            ("来源可追溯", "检索命中后难以回页", "source 中保留 page/table 标识", "工单03_PDF表格解析及检索优化/研发/table_rag_pipeline.py", "TopK 返回结果"),
        ],
        screenshot_completed=[
            ("截图/ticket03_topk_result.png", "真实 Milvus 检索结果，包含 host、collection、写入条数、查询语句与 TopK。", "python scripts/run_milvus_validation.py"),
        ],
        screenshot_pending=[],
        deploy_requires_milvus=True,
        deploy_notes=["当前真实联调统一依赖根目录 `docker-compose.milvus.yml`。"],
    ),
    TicketMeta(
        key="工单04_PDF图像内容解析及检索优化",
        name="工单04",
        short="PDF图像内容解析及检索优化",
        direction="PDF 图像抽取 + 图像文本化检索",
        goal="实现 PDF 图片提取、图像描述文本生成、Milvus 入库与图像相关问题检索。",
        dev_files=["image_rag_pipeline.py", "image_rag_demo.py", "changed_files.md", "core_logic.md"],
        run_commands=[
            "docker compose -f docker-compose.milvus.yml up -d",
            "python scripts/run_milvus_validation.py",
            "python 工单04_PDF图像内容解析及检索优化/研发/image_rag_demo.py --pdf <pdf路径> --collection rag_ticket04_images",
        ],
        test_level="真实 Milvus 联调完成 + dry-run 验证",
        validated_content="图像提取、图像文本 chunk 构建、`rag_ticket04_images` 检索验证。",
        current_result="已完成真实 Milvus 联调；写入 133 条图像相关记录，TopK 结果记录在 `测试/测试结果.md`。",
        limitations="OCR 真实效果指标、图像命中率评估仍待补充。",
        data_flow="PDF -> 图片提取 -> OCR/描述文本 -> chunk -> embedding -> Milvus -> TopK",
        design_boundary="当前交付图像文本化检索链路，不将 OCR 真实指标写成已完成。",
        optimize_points=[
            ("图像可检索化", "图片无法直接文本检索", "为图片生成描述文本与页码上下文", "工单04_PDF图像内容解析及检索优化/研发/image_rag_pipeline.py", "真实 Milvus 联调"),
            ("结果解释性", "命中结果缺少页码", "source 中保留 page/image 标识", "common/parsers/image_ocr_parser.py", "TopK 结果核对"),
        ],
        screenshot_completed=[
            ("截图/ticket04_topk_result.png", "真实 Milvus 检索结果，包含 host、collection、写入条数、查询语句与 TopK。", "python scripts/run_milvus_validation.py"),
        ],
        screenshot_pending=[
            ("OCR 真实效果截图", "尚未接入真实 OCR 引擎输出。", "Tesseract 或可用视觉 OCR 服务", "接入真实 OCR 后重跑工单04链路并补截图"),
        ],
        deploy_requires_milvus=True,
        deploy_notes=["OCR 为待补能力，当前部署说明只覆盖已存在脚本与 Milvus 联调。"],
    ),
    TicketMeta(
        key="工单11_Embedding模型微调",
        name="工单11",
        short="Embedding模型微调",
        direction="Embedding 数据构造与评估闭环",
        goal="提供样本对生成、三元组构造、训练脚本、评估脚本与 Milvus 重建脚本。",
        dev_files=["generate_pairs.py", "build_triplet_dataset.py", "train_embedding.py", "eval_embedding.py", "milvus_reindex.py", "changed_files.md", "core_logic.md"],
        run_commands=[
            "python 工单11_Embedding模型微调/研发/generate_pairs.py --input <input> --output <pairs.jsonl>",
            "python 工单11_Embedding模型微调/研发/eval_embedding.py --baseline <baseline.jsonl> --candidate <candidate.jsonl>",
        ],
        test_level="合成样本验证",
        validated_content="样本对生成、数据集构建、脚本级评估链路。",
        current_result="已完成脚本闭环与合成样本评估材料，尚未执行真实 GPU 训练。",
        limitations="真实训练、真实 Recall@K/MRR/nDCG 指标、Milvus 重建回归仍待补充。",
        data_flow="原始问答样本 -> pair/triplet 构造 -> 训练脚本 -> 评估脚本 -> 可选 Milvus 重建",
        design_boundary="当前交付训练材料与脚本闭环，不把合成样本结果写成正式训练结论。",
        optimize_points=[
            ("训练闭环", "样本构造与评估分散", "提供从 pairs 到评估到 reindex 的脚本链", "工单11_Embedding模型微调/研发", "脚本运行验证"),
        ],
        screenshot_completed=[],
        screenshot_pending=[
            ("Embedding 真实训练截图", "当前仅为合成样本验证，未执行真实 GPU 训练。", "GPU、真实训练数据、完整依赖", "运行 train_embedding.py 后补充训练日志截图"),
            ("真实评估对比截图", "未在真实评测集上运行 Recall@K/MRR/nDCG。", "真实评测集与 Milvus 回归环境", "运行 eval_embedding.py 与 milvus_reindex.py 后补图"),
        ],
        deploy_requires_milvus=False,
        deploy_notes=["Milvus 仅在 `milvus_reindex.py` 阶段需要，当前脚本部署不强依赖 Milvus。"],
    ),
    TicketMeta(
        key="工单12_LightRAG优化",
        name="工单12",
        short="LightRAG优化",
        direction="轻量图结构增强检索",
        goal="实现实体抽取、关系抽取、图结构存储、低层实体检索、高层主题检索与增量更新样例。",
        dev_files=["build_knowledge_graph.py", "lightrag_demo.py", "incremental_update_demo.py", "changed_files.md", "core_logic.md"],
        run_commands=[
            "python 工单12_LightRAG优化/研发/lightrag_demo.py --document tmp/ticket12_sample.txt",
            "python 工单12_LightRAG优化/研发/incremental_update_demo.py --document tmp/ticket12_sample.txt",
        ],
        test_level="合成样本验证",
        validated_content="规则抽取、图结构构建、LightRAG 样例检索、增量更新样例。",
        current_result="已完成可运行样例与说明文档，未做真实复杂问答集对比。",
        limitations="实体归一化、真实复杂问答集对比仍待补充。",
        data_flow="文本 -> 实体/关系抽取 -> 图结构 -> 主题/实体检索 -> 检索增强回答",
        design_boundary="当前交付轻量图增强示例，不声称已完成真实图谱评测。",
        optimize_points=[
            ("图增强检索", "纯向量召回缺少关系信息", "增加实体与关系层检索", "工单12_LightRAG优化/研发/build_knowledge_graph.py", "样本文本验证"),
        ],
        screenshot_completed=[],
        screenshot_pending=[
            ("LightRAG 与普通 RAG 对比截图", "尚未在真实复杂问答集上完成正式对比。", "真实评测集与归一化图谱", "后续补真实评测结果后截图"),
        ],
        deploy_requires_milvus=False,
        deploy_notes=["当前演示不强依赖 Milvus，重点是图结构增强逻辑。"],
    ),
    TicketMeta(
        key="工单14_低质量工业PDF解析修复",
        name="工单14",
        short="低质量工业PDF解析修复",
        direction="低质量 PDF 质量诊断与 OCR fallback 判断",
        goal="实现 PDF 质量检测、扫描件判断、OCR fallback 判断与图文块关联诊断。",
        dev_files=["industrial_pdf_repair_demo.py", "changed_files.md", "core_logic.md"],
        run_commands=[
            "python 工单14_低质量工业PDF解析修复/研发/industrial_pdf_repair_demo.py --pdf <pdf路径>",
        ],
        test_level="dry-run / 诊断验证",
        validated_content="低质量 PDF 诊断、扫描页判断、OCR fallback 判断。",
        current_result="已完成结构化诊断输出，未接入真实 OCR 恢复效果评估。",
        limitations="OCR fallback 效果、解析前后保留率统计仍待补充。",
        data_flow="PDF -> 质量检测 -> 扫描件判断 -> OCR fallback 决策 -> 图文块关联诊断",
        design_boundary="当前交付诊断与 fallback 判断，不把真实 OCR 恢复效果写成已完成。",
        optimize_points=[
            ("解析兜底", "低质量扫描件文本层不可用", "增加质量诊断与 OCR fallback 决策", "common/parsers/low_quality_pdf_parser.py", "诊断输出验证"),
        ],
        screenshot_completed=[],
        screenshot_pending=[
            ("OCR fallback 效果截图", "当前未接入真实 OCR 输出。", "低质量工业扫描 PDF 与 OCR 引擎", "完成真实 OCR 后补截图"),
        ],
        deploy_requires_milvus=False,
        deploy_notes=["当前脚本不依赖 Milvus，重点是解析修复诊断。"],
    ),
    TicketMeta(
        key="工单15_技术图纸与文本跨模态检索",
        name="工单15",
        short="技术图纸与文本跨模态检索",
        direction="图纸区域文本化 + Milvus 检索验证",
        goal="实现图纸区域提取、图文块关联、Milvus 入库与跨模态检索演示。",
        dev_files=["cross_modal_pipeline.py", "cross_modal_demo.py", "changed_files.md", "core_logic.md"],
        run_commands=[
            "docker compose -f docker-compose.milvus.yml up -d",
            "python scripts/run_milvus_validation.py",
            "python 工单15_技术图纸与文本跨模态检索/研发/cross_modal_demo.py --pdf <pdf路径> --collection rag_ticket15_cross_modal",
        ],
        test_level="真实 Milvus 联调完成 + dry-run 验证",
        validated_content="图文块抽取、`rag_ticket15_cross_modal` 入库、TopK 检索验证。",
        current_result="已完成真实 Milvus 联调；写入 133 条图文块记录，TopK 结果记录在 `测试/测试结果.md`。",
        limitations="正式跨模态 TopK 命中评估、真实视觉编码器评测仍待补充。",
        data_flow="PDF/图纸 -> 区域抽取 -> 图文块 -> embedding -> Milvus -> TopK 跨模态检索",
        design_boundary="当前交付上交版跨模态检索演示，不把真实视觉编码器评测写成已完成。",
        optimize_points=[
            ("图文关联", "图纸与文本片段难对齐", "构建统一图文块记录并保留 page/image 标识", "工单15_技术图纸与文本跨模态检索/研发/cross_modal_pipeline.py", "真实 Milvus 联调"),
        ],
        screenshot_completed=[
            ("截图/ticket15_topk_result.png", "真实 Milvus 检索结果，包含 host、collection、写入条数、查询语句与 TopK。", "python scripts/run_milvus_validation.py"),
        ],
        screenshot_pending=[
            ("真实视觉编码器评测截图", "当前仍使用本地可解释哈希向量做上交版联调。", "CLIP/VLM 编码器与真实图纸评测集", "接入真实跨模态编码器后重跑评估"),
        ],
        deploy_requires_milvus=True,
        deploy_notes=["当前真实联调统一依赖根目录 `docker-compose.milvus.yml`。"],
    ),
    TicketMeta(
        key="工单16_视觉语言模型调试与微调",
        name="工单16",
        short="视觉语言模型调试与微调",
        direction="VLM 数据转换、LoRA 配置与评估材料",
        goal="提供 IMDR 转 JSONL、LoRA 配置脚本、评估脚本与前后对比模板。",
        dev_files=["convert_imdr_to_jsonl.py", "train_vlm_lora.sh", "eval_vlm.py", "changed_files.md", "core_logic.md"],
        run_commands=[
            "python 工单16_视觉语言模型调试与微调/研发/convert_imdr_to_jsonl.py --input tmp/ticket16.csv --output tmp/ticket16.jsonl",
            "python 工单16_视觉语言模型调试与微调/研发/eval_vlm.py --predictions tmp/vlm_preds.jsonl --labels tmp/vlm_labels.jsonl",
        ],
        test_level="合成样本验证",
        validated_content="数据转换、LoRA 训练脚本模板、评估脚本。",
        current_result="已完成脚本与合成评估材料，未执行真实 GPU 微调。",
        limitations="GPU LoRA 微调、真实工业术语评估、图纸推理正确性评估仍待补充。",
        data_flow="IMDR/CSV -> JSONL -> LoRA 配置 -> 评估脚本 -> 对比模板",
        design_boundary="当前交付训练与评估材料，不把 GPU 微调结果写成已完成。",
        optimize_points=[
            ("数据可训练化", "原始样本难直接送入 VLM 训练", "统一转换为 JSONL", "工单16_视觉语言模型调试与微调/研发/convert_imdr_to_jsonl.py", "脚本运行验证"),
        ],
        screenshot_completed=[],
        screenshot_pending=[
            ("VLM 真实训练截图", "当前未执行 GPU 微调。", "GPU、VLM 权重、工业图纸训练集", "运行 train_vlm_lora.sh 后补截图"),
            ("真实评估截图", "当前评估仅基于合成样本。", "真实评测集与 GPU 推理环境", "运行 eval_vlm.py 后补截图"),
        ],
        deploy_requires_milvus=False,
        deploy_notes=["当前脚本不依赖 Milvus，重点是 VLM 数据与评估材料。"],
    ),
    TicketMeta(
        key="工单17_API并发瓶颈与资源泄漏优化",
        name="工单17",
        short="API并发瓶颈与资源泄漏优化",
        direction="FastAPI 并发接口 + Mock LLM 压测",
        goal="实现 FastAPI 并发接口、异步队列、资源释放与小规模压测脚本。",
        dev_files=["app.py", "service.py", "load_test.py", "locustfile.py", "changed_files.md", "core_logic.md"],
        run_commands=[
            "python -m uvicorn 工单17_API并发瓶颈与资源泄漏优化.研发.app:app --host 127.0.0.1 --port 18080",
            "python 工单17_API并发瓶颈与资源泄漏优化/研发/load_test.py --url http://127.0.0.1:18080/ask --requests 20 --concurrency 5",
        ],
        test_level="Mock LLM 小规模压测 / 合成样本验证",
        validated_content="并发接口、异步队列、资源释放、20 请求 / 并发 5 压测。",
        current_result="已验证 Mock LLM 场景下 p95=0.0470s，不代表真实 LLM/Milvus 全链路压测结果。",
        limitations="真实 LLM + 真实 Milvus 大规模压测、Locust 大规模压测、长时内存曲线仍待补充。",
        data_flow="请求 -> FastAPI -> semaphore/queue -> Mock LLM -> 响应；压测脚本独立统计 P95",
        design_boundary="当前只如实展示 Mock LLM 小规模压测，不写成真实 RAG 全链路压测。",
        optimize_points=[
            ("并发控制", "请求并发下资源竞争", "使用 semaphore 限流与异步队列", "工单17_API并发瓶颈与资源泄漏优化/研发/service.py", "load_test.py"),
            ("压测证据", "无量化结果难说明优化", "保留 requests/concurrency/p95/memory_growth 统计", "工单17_API并发瓶颈与资源泄漏优化/研发/load_test.py", "测试/测试结果.md"),
        ],
        screenshot_completed=[
            ("截图/ticket17_load_test_p95.png", "Mock LLM 小规模压测截图，包含并发数、请求数、P95、Mock LLM 标记与当前限制。", "python 工单17_API并发瓶颈与资源泄漏优化/研发/load_test.py --url http://127.0.0.1:18080/ask --requests 20 --concurrency 5"),
        ],
        screenshot_pending=[
            ("真实 LLM/Milvus 大规模压测截图", "当前未接入真实 LLM/Milvus 全链路压测。", "真实模型服务、Milvus 检索链路、Locust 或更大规模压测工具", "接入真实服务后重跑压测并补截图"),
        ],
        deploy_requires_milvus=False,
        deploy_notes=["当前已验证的是 Mock LLM 压测链路，不要求启动 Milvus。"],
    ),
]


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.strip() + "\n", encoding="utf-8")


def formal_screenshot_status(filename: str) -> str:
    return "已补充" if (ROOT / "docs" / "screenshots" / filename).exists() else "待人工补充"


def rel_file(ticket: TicketMeta, *parts: str) -> str:
    return f"{ticket.key}/" + "/".join(parts)


def make_design_readme(ticket: TicketMeta) -> str:
    return f"""
# {ticket.name} 设计说明

## 1. 工单目标

{ticket.goal}

## 2. 需求分析

- 方向：{ticket.direction}
- 交付目标：围绕当前仓库已有脚本与文档形成可演示、可解释、可上交的材料包。
- 验收重点：{ticket.validated_content}

## 3. 技术方案

- 复用 `common/` 下的解析、检索、Milvus、RAG 核心模块。
- 研发实现集中在 `研发/` 目录的真实脚本中。
- 测试证据以 `测试/测试结果.md`、`测试/截图说明.md` 和 `测试/截图/` 为准。

## 4. 流程图 Mermaid

```mermaid
flowchart LR
    A["输入数据"] --> B["解析/抽取"]
    B --> C["chunk 构建"]
    C --> D["Embedding"]
    D --> E["Milvus 或本地样例验证"]
    E --> F["TopK / 评估结果"]
    F --> G["测试结果与说明文档"]
```

## 5. 数据流说明

{ticket.data_flow}

## 6. 当前边界

{ticket.design_boundary}
"""


def make_dev_readme(ticket: TicketMeta) -> str:
    file_lines = "\n".join(f"- `{name}`" for name in ticket.dev_files)
    module_lines = "\n".join(f"- `{name}`：见 `{rel_file(ticket, '研发', name)}`。" for name in ticket.dev_files if name.endswith((".py", ".sh", ".md")))
    command_lines = "\n".join(f"- `{cmd}`" for cmd in ticket.run_commands)
    return f"""
# {ticket.name} 研发说明

## 1. 实现内容

- {ticket.goal}
- 当前实现严格基于仓库中已存在的真实脚本与说明文档，不补写不存在的模块。

## 2. 核心代码路径

{file_lines}

## 3. 模块职责

{module_lines}

## 4. 运行方式

{command_lines}

## 5. 当前限制

{ticket.limitations}
"""


def make_test_readme(ticket: TicketMeta) -> str:
    status_lines = [
        f"- 已完成：{ticket.current_result}",
        f"- 当前验证级别：{ticket.test_level}",
    ]
    if ticket.screenshot_pending:
        status_lines.append("- 待补充：部分截图或真实环境指标仍未补齐，详见 `截图说明.md`。")
    else:
        status_lines.append("- 待补充：无。")
    command_lines = "\n".join(f"- `{cmd}`" for cmd in ticket.run_commands)
    return f"""
# {ticket.name} 测试说明

## 1. 测试目标

- 验证 {ticket.validated_content}
- 保证测试口径与当前真实运行结果一致，不把 dry-run、Mock LLM 或待补环境写成已完成。

## 2. 测试命令

{command_lines}

## 3. 测试结果文件

- [`测试结果.md`](./测试结果.md)
- [`测试说明.md`](./测试说明.md)
- [`测试用例.md`](./测试用例.md)

## 4. 截图目录

- [`截图/`](./截图/)
- [`截图说明.md`](./截图说明.md)

## 5. 已完成 / 待补充

{chr(10).join(status_lines)}
"""


def make_opt_readme(ticket: TicketMeta) -> str:
    table_rows = "\n".join(
        f"| {point} | {problem} | {solution} | `{module}` | {verify} |"
        for point, problem, solution, module, verify in ticket.optimize_points
    )
    return f"""
# {ticket.name} 优化说明

| 优化点 | 问题 | 方案 | 涉及模块 | 验证方式 |
| --- | --- | --- | --- | --- |
{table_rows}
"""


def make_deploy_readme(ticket: TicketMeta) -> str:
    install_lines = ["- `python -m pip install -r requirements.txt`"]
    run_lines = [f"- `{cmd}`" for cmd in ticket.run_commands]
    if ticket.deploy_requires_milvus:
        milvus_lines = [
            "- 先确认 Docker Desktop 已启动。",
            "- 启动 Milvus Standalone：`docker compose -f docker-compose.milvus.yml up -d`",
            "- 默认联调地址：`http://127.0.0.1:19530`",
        ]
    else:
        milvus_lines = [
            "- 当前工单的已验证链路不强依赖 Milvus。",
            "- 如后续补充与 Milvus 相关的脚本联调，可使用：`docker compose -f docker-compose.milvus.yml up -d`。",
        ]
    faq_lines = [
        "- 若命令中引用的输入文件不存在，应先准备真实样本文件再运行。",
        "- 若出现环境依赖缺失，应先按 `requirements.txt` 安装。",
    ]
    return f"""
# {ticket.name} 部署说明

## 1. 环境要求

- Python 3.11+ 或当前仓库已验证的 Python 环境
- Windows PowerShell 或兼容 Shell
- {('Docker Desktop（本工单真实联调依赖 Milvus）' if ticket.deploy_requires_milvus else 'Docker Desktop（仅在后续补 Milvus 相关链路时需要）')}

## 2. 依赖安装

{chr(10).join(install_lines)}

## 3. 运行命令

{chr(10).join(run_lines)}

## 4. Milvus / Docker 依赖

{chr(10).join(milvus_lines)}

## 5. 常见问题

{chr(10).join(faq_lines)}

## 6. 当前限制

{ticket.limitations}
"""


def make_deploy_script(ticket: TicketMeta) -> str:
    lines = [
        "#!/usr/bin/env bash",
        "set -euo pipefail",
        "",
        f'echo "[{ticket.name}] 安装依赖"',
        "python -m pip install -r requirements.txt",
        "",
    ]
    if ticket.deploy_requires_milvus:
        lines.extend(
            [
                f'echo "[{ticket.name}] 启动 Milvus Standalone"',
                "docker compose -f ../../docker-compose.milvus.yml up -d",
                "",
            ]
        )
    else:
        lines.extend(
            [
                f'echo "[{ticket.name}] 当前已验证链路不强依赖 Milvus，如后续需要可手动执行："',
                'echo "docker compose -f ../../docker-compose.milvus.yml up -d"',
                "",
            ]
        )
    lines.append(f'echo "[{ticket.name}] 可执行命令"')
    for cmd in ticket.run_commands:
        lines.append(f'echo "{cmd}"')
    lines.append("")
    return "\n".join(lines)


def make_screenshot_doc(ticket: TicketMeta) -> str:
    shot_dir = ROOT / ticket.key / "测试" / "截图"
    real_images = sorted(p.name for p in shot_dir.glob("*.png"))
    if real_images:
        completed = "\n".join(f"- 已补真实截图：`{name}`" for name in real_images)
    else:
        completed = "- 当前没有已补的真实截图。"

    expected = EXPECTED_TICKET_SCREENSHOTS.get(ticket.key, [])
    pending_blocks: list[str] = []
    if expected:
        for name in expected:
            if name not in real_images:
                pending_blocks.append(f"- 待补真实截图：`{name}`")
    else:
        pending_blocks.append("- 待补真实截图：待人工补充真实截图（保存在 `测试/截图/`，文件名按实际内容确定）。")

    for name, reason, env, later in ticket.screenshot_pending:
        pending_blocks.append(f"- 待补真实截图：{name}\n  - 未补原因：{reason}\n  - 需要的环境：{env}\n  - 后续补充方式：{later}")

    pending = "\n".join(pending_blocks) if pending_blocks else "- 待补真实截图：无。"
    return f"""
# {ticket.name} 截图说明

## 真实截图口径

{completed}

{pending}

## 截图方式

- 手动运行对应命令后，使用系统截图工具截取终端、文件结构、Markdown 预览或结果页面。
- 截图不能伪造，不展示未真实运行结果。
- `docs/generated_evidence/` 中的脚本生成图仅为辅助证据，不作为正式真实截图。
"""


def materials_section(ticket: TicketMeta) -> str:
    return "\n".join(
        [
            f"- 设计：[`README.md`](./{ticket.key}/设计/README.md) / [`需求分析.md`](./{ticket.key}/设计/需求分析.md) / [`技术方案.md`](./{ticket.key}/设计/技术方案.md) / [`流程图.md`](./{ticket.key}/设计/流程图.md)",
            f"- 研发：[`README.md`](./{ticket.key}/研发/README.md) / [`changed_files.md`](./{ticket.key}/研发/changed_files.md) / [`core_logic.md`](./{ticket.key}/研发/core_logic.md)",
            f"- 测试：[`README.md`](./{ticket.key}/测试/README.md) / [`测试说明.md`](./{ticket.key}/测试/测试说明.md) / [`测试用例.md`](./{ticket.key}/测试/测试用例.md) / [`测试结果.md`](./{ticket.key}/测试/测试结果.md) / [`截图说明.md`](./{ticket.key}/测试/截图说明.md)",
            f"- 优化：[`README.md`](./{ticket.key}/优化/README.md) / [`优化说明.md`](./{ticket.key}/优化/优化说明.md) / [`优化前后对比.md`](./{ticket.key}/优化/优化前后对比.md) / [`当前限制.md`](./{ticket.key}/优化/当前限制.md)",
            f"- 部署：[`README.md`](./{ticket.key}/部署/README.md) / [`requirements.txt`](./{ticket.key}/部署/requirements.txt) / [`deploy.sh`](./{ticket.key}/部署/deploy.sh) / [`部署文档.md`](./{ticket.key}/部署/部署文档.md)",
        ]
    )


def build_root_readme() -> str:
    directory_rows = "\n".join(
        f"| {ticket.name} | {ticket.direction} | [设计](./{ticket.key}/设计/README.md) | [研发](./{ticket.key}/研发/README.md) | [测试](./{ticket.key}/测试/README.md) | [优化](./{ticket.key}/优化/README.md) | [部署](./{ticket.key}/部署/README.md) | {ticket.test_level} |"
        for ticket in TICKETS
    )
    capability_rows = "\n".join(
        f"| {ticket.name} | {ticket.validated_content} | `./{ticket.key}/研发/` | {ticket.test_level} | {ticket.current_result} | {ticket.limitations} |"
        for ticket in TICKETS
    )
    acceptance_rows = "\n".join(
        [
            "| 工单03 | 真实 Milvus 联调完成 | `rag_ticket03_tables` 写入与 TopK 检索 | `python scripts/run_milvus_validation.py` / `工单03_PDF表格解析及检索优化/测试/测试结果.md` | 已完成真实联调 | 正式召回率、人工标注命中率 |",
            "| 工单04 | 真实 Milvus 联调完成 | `rag_ticket04_images` 写入与 TopK 检索 | `python scripts/run_milvus_validation.py` / `工单04_PDF图像内容解析及检索优化/测试/测试结果.md` | 已完成真实联调 | OCR 效果、图像命中率评估 |",
            "| 工单11 | 合成样本验证 | 脚本闭环与评估材料 | `工单11_Embedding模型微调/测试/测试结果.md` | 脚本可运行 | 真实 GPU 训练与评估 |",
            "| 工单12 | 合成样本验证 | 样本文本 LightRAG 演示 | `工单12_LightRAG优化/测试/测试结果.md` | 样例可运行 | 真实复杂问答集对比 |",
            "| 工单14 | dry-run / 诊断验证 | 质量检测与 OCR fallback 判断 | `工单14_低质量工业PDF解析修复/测试/测试结果.md` | 诊断链路可运行 | OCR 恢复效果统计 |",
            "| 工单15 | 真实 Milvus 联调完成 | `rag_ticket15_cross_modal` 写入与 TopK 检索 | `python scripts/run_milvus_validation.py` / `工单15_技术图纸与文本跨模态检索/测试/测试结果.md` | 已完成真实联调 | 正式跨模态 TopK 命中评估 |",
            "| 工单16 | 合成样本验证 | 数据转换、LoRA 配置、评估脚本 | `工单16_视觉语言模型调试与微调/测试/测试结果.md` | 脚本可运行 | GPU 微调与真实评估 |",
            "| 工单17 | Mock LLM 小规模压测 | 并发 5 / 请求 20 / p95=0.0470s | `工单17_API并发瓶颈与资源泄漏优化/测试/测试结果.md` | 已完成 Mock 压测 | 非真实 LLM/Milvus 全链路压测 |",
        ]
    )
    materials_blocks = "\n\n".join(
        f"### {ticket.name}\n\n{materials_section(ticket)}" for ticket in TICKETS
    )
    screenshot_rows = "\n".join(
        f"| `docs/screenshots/{filename}` | {proof} | {formal_screenshot_status(filename)} |"
        for filename, proof in FORMAL_SCREENSHOTS
    )
    return f"""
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

非重点工单：

- 工单08、工单09 的 Graph+RAG 方向不做重点实现，由工单12 LightRAG 覆盖图结构增强方向。

## 2. 工单目录展示

| 工单 | 方向 | 设计 | 研发 | 测试 | 优化 | 部署 | 当前状态 |
| -- | -- | -- | -- | -- | -- | -- | -- |
{directory_rows}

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
{capability_rows}

## 6. 验收状态总览表

| 工单 | 验证级别 | 已验证内容 | 命令 / 文件 | 当前结果 | 未完成项 |
| -- | -- | -- | -- | -- | -- |
{acceptance_rows}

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

{materials_blocks}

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
{screenshot_rows}

`docs/generated_evidence/` 为基于真实命令输出生成的辅助证据图，不作为正式运行截图。

## 11. 当前限制

- OCR 真实识别效果待补充。
- VLM GPU 微调指标待补充。
- 大规模压测数据待补充。
- 工单17 当前仅为 Mock LLM 小规模压测，不是现实 RAG 全链路压测。
- 工单08、工单09 的 Graph+RAG 不做重点实现，由工单12 LightRAG 作为图结构增强方向展示。
"""


def ensure_ticket_dirs(ticket: TicketMeta) -> None:
    screenshot_dir = ROOT / ticket.key / "测试" / "截图"
    screenshot_dir.mkdir(parents=True, exist_ok=True)
    gitkeep = screenshot_dir / ".gitkeep"
    if not gitkeep.exists():
        gitkeep.write_text("", encoding="utf-8")


def refresh_ticket(ticket: TicketMeta) -> None:
    ensure_ticket_dirs(ticket)
    write_text(ROOT / ticket.key / "设计" / "README.md", make_design_readme(ticket))
    write_text(ROOT / ticket.key / "研发" / "README.md", make_dev_readme(ticket))
    write_text(ROOT / ticket.key / "测试" / "README.md", make_test_readme(ticket))
    write_text(ROOT / ticket.key / "优化" / "README.md", make_opt_readme(ticket))
    write_text(ROOT / ticket.key / "部署" / "README.md", make_deploy_readme(ticket))
    write_text(ROOT / ticket.key / "测试" / "截图说明.md", make_screenshot_doc(ticket))
    write_text(ROOT / ticket.key / "部署" / "deploy.sh", make_deploy_script(ticket))


def main() -> None:
    write_text(ROOT / "README.md", build_root_readme())
    for ticket in TICKETS:
        refresh_ticket(ticket)
    print("GitHub submission docs refreshed.")


if __name__ == "__main__":
    main()
