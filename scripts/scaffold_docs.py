from __future__ import annotations

from pathlib import Path
from textwrap import dedent


ROOT = Path(__file__).resolve().parents[1]


TICKETS = {
    "03": {
        "folder": "工单03_PDF表格解析及检索优化",
        "title": "PDF表格解析及检索优化",
        "goal": "实现 PDF 表格抽取、Markdown 转换、表格 chunk 构建、Milvus 入库与来源可回溯问答。",
        "highlights": [
            "PDF 表格抽取与结构清洗",
            "表格 Markdown 化与 chunk 切分",
            "Milvus 表格向量索引",
            "表格问题检索与来源返回",
        ],
        "code_files": [
            "研发/table_rag_pipeline.py",
            "研发/table_rag_demo.py",
        ],
        "requirements": ["pymupdf", "pandas", "pymilvus", "requests"],
        "run_cmd": "python 工单03_PDF表格解析及检索优化/研发/table_rag_demo.py --pdf <pdf路径> --collection rag_ticket03_tables",
        "test_cmd": "python 工单03_PDF表格解析及检索优化/研发/table_rag_demo.py --dry-run --pdf <pdf路径>",
        "limits": "复杂跨页表格和扫描件表格的准确率依赖 OCR 与后处理规则，当前仅提供可扩展接口。",
        "next_steps": "补充 Camelot/Tabula 专项表格解析链路，并在真实工业 PDF 上补齐召回与命中率统计。",
    },
    "04": {
        "folder": "工单04_PDF图像内容解析及检索优化",
        "title": "PDF图像内容解析及检索优化",
        "goal": "实现 PDF 图片提取、OCR/图像描述生成、图像 chunk 构建、Milvus 入库与图像相关问答。",
        "highlights": [
            "PDF 图片区域提取",
            "OCR 与图像描述拼接",
            "图像 chunk 与来源字段构建",
            "图像问题检索与回答引用",
        ],
        "code_files": [
            "研发/image_rag_pipeline.py",
            "研发/image_rag_demo.py",
        ],
        "requirements": ["pymupdf", "pillow", "pymilvus", "requests"],
        "run_cmd": "python 工单04_PDF图像内容解析及检索优化/研发/image_rag_demo.py --pdf <pdf路径> --collection rag_ticket04_images",
        "test_cmd": "python 工单04_PDF图像内容解析及检索优化/研发/image_rag_demo.py --dry-run --pdf <pdf路径>",
        "limits": "本地未预装 OCR 引擎，默认走占位描述或外部兼容接口；真实 OCR 指标需后续运行补充。",
        "next_steps": "补接 Tesseract 或视觉模型服务，补充图像检索 TopK 命中率与失败样例分析。",
    },
    "11": {
        "folder": "工单11_Embedding模型微调",
        "title": "Embedding模型微调",
        "goal": "实现样本生成、triplet 构建、微调、评估、Milvus 重建索引的完整闭环。",
        "highlights": [
            "问答对与 hard negative 采样",
            "Triplet 数据集构建",
            "SentenceTransformer 微调脚本",
            "Recall/MRR/nDCG/Hit Rate 评估与失败案例分析",
        ],
        "code_files": [
            "研发/generate_pairs.py",
            "研发/build_triplet_dataset.py",
            "研发/train_embedding.py",
            "研发/eval_embedding.py",
            "研发/milvus_reindex.py",
        ],
        "requirements": ["sentence-transformers", "datasets", "torch", "pandas", "pymilvus"],
        "run_cmd": "python 工单11_Embedding模型微调/研发/train_embedding.py --pairs data/pairs.jsonl --output-dir outputs/embedding-model",
        "test_cmd": "python 工单11_Embedding模型微调/研发/eval_embedding.py --baseline baseline.json --candidate candidate.json",
        "limits": "当前仓库只提供训练与评估脚本，不附带真实标注集；对比指标需要在真实数据和 GPU 环境下运行后补充。",
        "next_steps": "接入真实工单语料，沉淀 hard negative 样本池，并补充 Milvus 重建前后线上回归验证。",
    },
    "12": {
        "folder": "工单12_LightRAG优化",
        "title": "LightRAG优化",
        "goal": "实现实体/关系抽取、图结构存储、双层检索、增量更新与普通 RAG 对比。",
        "highlights": [
            "实体与关系抽取",
            "图结构 JSON 存储",
            "低层实体检索与高层主题检索",
            "增量更新与普通 RAG 对比",
        ],
        "code_files": [
            "研发/build_knowledge_graph.py",
            "研发/lightrag_demo.py",
            "研发/incremental_update_demo.py",
        ],
        "requirements": ["pymilvus", "requests"],
        "run_cmd": "python 工单12_LightRAG优化/研发/lightrag_demo.py --document docs/sample.txt --collection rag_ticket12_docs",
        "test_cmd": "python 工单12_LightRAG优化/研发/incremental_update_demo.py --dry-run",
        "limits": "当前图谱抽取以规则与兼容 LLM 接口为主，复杂推理深度依赖上游模型能力。",
        "next_steps": "补充行业术语词典与实体别名归一化，并用真实复杂问答集对比普通 RAG 与 LightRAG 结果差异。",
    },
    "14": {
        "folder": "工单14_低质量工业PDF解析修复",
        "title": "低质量工业PDF解析修复",
        "goal": "实现质量检测、扫描件判断、OCR fallback、图文块关联与解析前后信息保留对比。",
        "highlights": [
            "PDF 质量检测",
            "扫描件判定",
            "OCR fallback",
            "图文块关联与保留率报告",
        ],
        "code_files": ["研发/industrial_pdf_repair_demo.py"],
        "requirements": ["pymupdf", "pillow", "requests"],
        "run_cmd": "python 工单14_低质量工业PDF解析修复/研发/industrial_pdf_repair_demo.py --pdf <pdf路径>",
        "test_cmd": "python 工单14_低质量工业PDF解析修复/研发/industrial_pdf_repair_demo.py --dry-run --pdf <pdf路径>",
        "limits": "若无 OCR 服务，仅能输出质量诊断与 fallback 建议，真实字符恢复率需部署 OCR 后补充。",
        "next_steps": "补接工业扫描件样本集，统计 OCR 前后字段保留率、漏字率和页级恢复情况。",
    },
    "15": {
        "folder": "工单15_技术图纸与文本跨模态检索",
        "title": "技术图纸与文本跨模态检索",
        "goal": "实现图纸区域提取、图号/页码/图注识别、图文块关联、跨模态检索与 TopK 命中评估。",
        "highlights": [
            "图纸区域切分",
            "图号/页码/图注识别",
            "图文块关联",
            "跨模态检索与 TopK 评估",
        ],
        "code_files": ["研发/cross_modal_demo.py"],
        "requirements": ["pymupdf", "pillow", "pymilvus", "requests"],
        "run_cmd": "python 工单15_技术图纸与文本跨模态检索/研发/cross_modal_demo.py --pdf <pdf路径> --collection rag_ticket15_cross_modal",
        "test_cmd": "python 工单15_技术图纸与文本跨模态检索/研发/cross_modal_demo.py --dry-run --pdf <pdf路径>",
        "limits": "当前跨模态实现采用统一文本语义空间做演示，视觉编码器替换后才能得到更强图像细节区分能力。",
        "next_steps": "补接 CLIP/VLM 编码器，对真实技术图纸集完成 TopK 命中评估与误召回分析。",
    },
    "16": {
        "folder": "工单16_视觉语言模型调试与微调",
        "title": "视觉语言模型调试与微调",
        "goal": "实现 IMDR 转 JSONL、LoRA 配置、训练脚本、评估脚本与前后对比报告模板。",
        "highlights": [
            "IMDR 数据转 JSONL",
            "VLM LoRA 配置",
            "训练脚本与评估脚本",
            "工业术语与图纸推理评估模板",
        ],
        "code_files": [
            "研发/convert_imdr_to_jsonl.py",
            "研发/train_vlm_lora.sh",
            "研发/eval_vlm.py",
        ],
        "requirements": ["transformers", "peft", "accelerate", "datasets", "pillow"],
        "run_cmd": "bash 工单16_视觉语言模型调试与微调/研发/train_vlm_lora.sh",
        "test_cmd": "python 工单16_视觉语言模型调试与微调/研发/eval_vlm.py --predictions preds.jsonl --labels labels.jsonl",
        "limits": "未附带真实工业图纸训练集与 GPU 训练日志，微调前后指标模板已提供，结果需真实运行后补充。",
        "next_steps": "补充术语词表、链路日志与多轮错误分析，形成可答辩的 VLM 调参与回归材料。",
    },
    "17": {
        "folder": "工单17_API并发瓶颈与资源泄漏优化",
        "title": "API并发瓶颈与资源泄漏优化",
        "goal": "实现 FastAPI 并发接口、连接池管理、异步队列、资源释放与压测统计链路。",
        "highlights": [
            "FastAPI 并发问答接口",
            "连接池与资源生命周期管理",
            "异步队列限流",
            "P95 延迟与内存增长记录",
        ],
        "code_files": [
            "研发/app.py",
            "研发/service.py",
            "研发/load_test.py",
            "研发/locustfile.py",
        ],
        "requirements": ["fastapi", "uvicorn", "httpx", "psutil", "locust", "requests"],
        "run_cmd": "uvicorn 工单17_API并发瓶颈与资源泄漏优化.研发.app:app --host 0.0.0.0 --port 18080",
        "test_cmd": "python 工单17_API并发瓶颈与资源泄漏优化/研发/load_test.py --url http://127.0.0.1:18080/ask --requests 50 --concurrency 10",
        "limits": "压测与内存增长当前只提供脚本和统计逻辑，真实 P95、吞吐、泄漏趋势需启动服务后运行补充。",
        "next_steps": "在真实 Milvus/LLM 接口场景下采集优化前后数据，并补充火焰图或资源快照佐证瓶颈点。",
    },
}


ROOT_README = dedent(
    """
    # RAG实训工单

    本项目按“上交版”目标整理与实现，强调目录清晰、材料完整、核心功能可运行、可演示、可解释。

    ## 实现原则

    - 向量数据库统一使用 Milvus，不使用 Chroma、FAISS 或纯本地向量库替代。
    - 工单 03、04、11、12 为完整实现重点。
    - 工单 14、15、16、17 按优先级补齐可运行脚本、说明文档与部署材料。
    - 工单 08、09 不做完整实现，以 README 说明由工单 12 LightRAG 覆盖图结构增强能力。
    - 任何训练、压测、评估结果若未真实运行，一律标记为“待运行后补充”。

    ## 目录说明

    - `common/`: 复用模块，包含 Milvus 封装、解析器、检索器、RAG 核心、评估器、LLM 客户端与工具函数。
    - `工单03_*` 到 `工单17_*`: 每个重点工单均包含 `设计/研发/测试/优化/部署` 五类材料。
    - `非重点工单说明/`: 记录 08、09 不纳入重点实现的原因与替代方案。

    ## 推荐启动顺序

    1. 启动 Milvus Standalone。
    2. 安装对应工单目录 `部署/requirements.txt` 中的依赖。
    3. 先运行工单 03、04 的 demo 验证解析与入库链路。
    4. 再运行工单 11、12 的训练/评估或图检索脚本。
    5. 最后演示工单 14-17 的修复、跨模态、VLM 和并发优化脚本。

    ## 当前验证状态

    - 已完成目录与代码骨架搭建。
    - 解析、检索、评估、并发优化脚本提供最小可运行实现。
    - OCR、真实 Embedding/VLM 微调、Milvus 联调、压测指标需要按各工单测试说明在本地或容器环境中真实运行后补充结果。
    """
).strip() + "\n"


NON_PRIORITY_FILES = {
    "非重点工单说明/工单08_GraphRAG金融问答_README.md": dedent(
        """
        # 工单08 GraphRAG 金融问答说明

        本次不纳入重点实现，图结构增强能力由工单12 LightRAG 完成。

        原因：
        - 当前上交版以统一 Milvus + LightRAG 主线为核心。
        - 工单 08 与工单 12 在图增强问答方向上存在明显重叠。
        - 为避免重复建设，本次仅保留目录说明，不再单独实现 GraphRAG 金融问答代码。
        """
    ).strip() + "\n",
    "非重点工单说明/工单09_GraphRAG相关_README.md": dedent(
        """
        # 工单09 GraphRAG 相关说明

        本次不纳入重点实现，图结构增强能力由工单12 LightRAG 完成。

        处理策略：
        - 保留说明文档，避免目录缺失。
        - 图实体、关系、双层检索、增量更新统一在工单 12 中交付。
        """
    ).strip() + "\n",
}


def write_file(relative_path: str, content: str) -> None:
    path = ROOT / relative_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def ticket_design_readme(ticket_id: str, meta: dict) -> str:
    bullets = "\n".join(f"- {item}" for item in meta["highlights"])
    return dedent(
        f"""
        # 工单{ticket_id} 设计说明

        ## 目标

        {meta["goal"]}

        ## 范围

        {bullets}

        ## 交付边界

        - 以“上交版”可运行演示和可解释性为目标。
        - 统一接入 Milvus，保留真实运行依赖说明。
        - 未真实运行的指标统一标记为“待运行后补充”。
        """
    ).strip() + "\n"


def ticket_requirement(ticket_id: str, meta: dict) -> str:
    return dedent(
        f"""
        # 工单{ticket_id} 需求分析

        ## 业务目标

        {meta["goal"]}

        ## 输入输出

        - 输入：文档、查询、样本集或评估配置。
        - 输出：结构化中间结果、Milvus 检索结果、评估报告或部署说明。

        ## 验收要点

        - 目录与材料完整。
        - 核心脚本可执行。
        - 关键链路可讲解、可演示。
        - 测试、优化、部署文档齐全。
        """
    ).strip() + "\n"


def ticket_solution(ticket_id: str, meta: dict) -> str:
    return dedent(
        f"""
        # 工单{ticket_id} 技术方案

        ## 技术选型

        - 向量数据库：Milvus
        - 文档解析：PyMuPDF 为主，按需接 OCR/视觉接口
        - 检索策略：向量检索 + 可选 BM25/规则重排
        - LLM 接口：OpenAI 兼容接口 + 本地 Mock

        ## 实现思路

        1. 解析阶段输出标准化 chunk 与 metadata。
        2. 入库阶段统一走 `common/milvus_store/`。
        3. 检索阶段复用 `common/retrievers/` 与 `common/rag_core/`。
        4. 评估与对比阶段输出真实结果或明确标记待补。

        ## 风险控制

        - 外部依赖不可用时，保留 dry-run 与 mock 模式。
        - 真实训练、OCR、压测未运行时只保留脚本与模板，不伪造数据。
        """
    ).strip() + "\n"


def ticket_flow(ticket_id: str, meta: dict) -> str:
    flow_items = "\n".join(f'    B --> "{item}"' for item in meta["highlights"])
    return dedent(
        f"""
        # 工单{ticket_id} 流程图

        ```mermaid
        flowchart TD
            A["输入数据"] --> B["解析与标准化"]
        {flow_items}
            B --> C["Milvus 入库/索引"]
            C --> D["检索与问答/评估"]
            D --> E["测试、优化、部署输出"]
        ```
        """
    ).strip() + "\n"


def ticket_dev_readme(ticket_id: str, meta: dict) -> str:
    files = "\n".join(f"- `{file}`" for file in meta["code_files"])
    return dedent(
        f"""
        # 工单{ticket_id} 研发说明

        ## 已实现内容

        - 完成核心脚本搭建。
        - 复用 `common/` 模块，统一 Milvus 接口与检索流程。
        - 提供 dry-run 或 mock 模式，便于无外部依赖时演示结构化流程。

        ## 核心代码

        {files}
        """
    ).strip() + "\n"


def ticket_changed_files(ticket_id: str, meta: dict) -> str:
    files = "\n".join(f"- {file}" for file in meta["code_files"])
    return dedent(
        f"""
        # 工单{ticket_id} changed_files

        本工单新增或重点修改文件如下：

        {files}

        共享复用文件见 `common/` 目录。
        """
    ).strip() + "\n"


def ticket_core_logic(ticket_id: str, meta: dict) -> str:
    return dedent(
        f"""
        # 工单{ticket_id} core_logic

        ## 主流程

        1. 读取输入文档、数据集或请求参数。
        2. 通过 `common/parsers/`、`common/rag_core/` 做结构化与 chunk 化。
        3. 通过 `common/milvus_store/` 与 `common/retrievers/` 完成入库和检索。
        4. 通过 `common/evaluators/` 输出评估数据，真实未运行项标注为“待运行后补充”。
        """
    ).strip() + "\n"


def ticket_test_desc(ticket_id: str, meta: dict) -> str:
    return dedent(
        f"""
        # 工单{ticket_id} 测试说明

        ## 测试目标

        验证脚本可执行、参数可识别、核心链路无语法错误，且在依赖就绪时可完成 Milvus/模型联调。

        ## 推荐命令

        ```bash
        {meta["test_cmd"]}
        ```
        """
    ).strip() + "\n"


def ticket_test_cases(ticket_id: str, meta: dict) -> str:
    return dedent(
        f"""
        # 工单{ticket_id} 测试用例

        | 用例编号 | 场景 | 预期 |
        | --- | --- | --- |
        | {ticket_id}-01 | dry-run 运行 | 输出结构化中间结果，不访问外部服务 |
        | {ticket_id}-02 | 真实依赖联调 | 成功连接 Milvus/模型接口并返回结果 |
        | {ticket_id}-03 | 异常参数输入 | 返回明确错误信息 |
        """
    ).strip() + "\n"


def ticket_test_result(ticket_id: str) -> str:
    return dedent(
        f"""
        # 工单{ticket_id} 测试结果

        - 语法级检查：待运行后补充
        - dry-run 结果：待运行后补充
        - 真实依赖联调结果：待运行后补充
        - 指标或截图证据：待运行后补充
        """
    ).strip() + "\n"


def ticket_screenshot(ticket_id: str) -> str:
    return dedent(
        f"""
        # 工单{ticket_id} 截图说明

        建议补充以下截图：

        - 命令行运行截图
        - Milvus/服务启动截图
        - 检索结果或评估报告截图

        当前状态：待运行后补充
        """
    ).strip() + "\n"


def ticket_opt_readme(ticket_id: str, meta: dict) -> str:
    return dedent(
        f"""
        # 工单{ticket_id} 优化说明

        当前版本面向上交版交付，优化重点放在结构统一、异常可解释、dry-run 可演示和核心链路最小可运行。

        后续可继续优化：
        - 提升真实模型与 OCR/视觉编码器效果。
        - 增加更细粒度的缓存、重排和并发控制。
        - 补齐真实测试数据和长期维护监控。
        """
    ).strip() + "\n"


def ticket_opt_compare(ticket_id: str) -> str:
    return dedent(
        f"""
        # 工单{ticket_id} 优化前后对比

        | 维度 | 优化前 | 优化后 |
        | --- | --- | --- |
        | 目录组织 | 工单资料分散或未实现 | 按设计/研发/测试/优化/部署统一整理 |
        | 核心脚本 | 缺失 | 已补齐最小可运行实现 |
        | 评估材料 | 不完整 | 已给出测试与结果模板 |
        | 真实指标 | 待运行 | 待运行后补充 |
        """
    ).strip() + "\n"


def ticket_limits(ticket_id: str, meta: dict) -> str:
    return dedent(
        f"""
        # 工单{ticket_id} 当前限制

        {meta["limits"]}
        """
    ).strip() + "\n"


def ticket_requirements(meta: dict) -> str:
    return "\n".join(meta["requirements"]) + "\n"


def ticket_deploy_sh(ticket_id: str, meta: dict) -> str:
    return dedent(
        f"""
        #!/usr/bin/env bash
        set -euo pipefail

        echo "[工单{ticket_id}] 启动 Milvus Standalone（如已启动可跳过）"
        docker run -d --name milvus-standalone \\
          -p 19530:19530 \\
          -p 9091:9091 \\
          milvusdb/milvus:v2.4.13 milvus run standalone || true

        echo "[工单{ticket_id}] 安装依赖"
        python -m pip install -r requirements.txt

        echo "[工单{ticket_id}] 运行示例"
        echo "{meta['run_cmd']}"
        """
    ).strip() + "\n"


def ticket_deploy_doc(ticket_id: str, meta: dict) -> str:
    return dedent(
        f"""
        # 工单{ticket_id} 部署文档

        ## 依赖

        - Python 3.10+
        - Docker（用于启动 Milvus）
        - 对应 `requirements.txt` 中的 Python 包

        ## 部署步骤

        1. 启动 Milvus Standalone。
        2. 安装依赖：`python -m pip install -r requirements.txt`
        3. 配置环境变量：`OPENAI_API_BASE`、`OPENAI_API_KEY`、`MILVUS_URI`
        4. 运行命令：

        ```bash
        {meta["run_cmd"]}
        ```

        ## 说明

        - 无法连接外部模型服务时，可先使用 dry-run 或 mock 模式验证流程。
        - 真实运行结果、压测数据、训练指标需执行后补充到测试目录。
        """
    ).strip() + "\n"


def scaffold_ticket(ticket_id: str, meta: dict) -> None:
    folder = meta["folder"]
    write_file(f"{folder}/设计/README.md", ticket_design_readme(ticket_id, meta))
    write_file(f"{folder}/设计/需求分析.md", ticket_requirement(ticket_id, meta))
    write_file(f"{folder}/设计/技术方案.md", ticket_solution(ticket_id, meta))
    write_file(f"{folder}/设计/流程图.md", ticket_flow(ticket_id, meta))

    write_file(f"{folder}/研发/README.md", ticket_dev_readme(ticket_id, meta))
    write_file(f"{folder}/研发/changed_files.md", ticket_changed_files(ticket_id, meta))
    write_file(f"{folder}/研发/core_logic.md", ticket_core_logic(ticket_id, meta))

    write_file(f"{folder}/测试/测试说明.md", ticket_test_desc(ticket_id, meta))
    write_file(f"{folder}/测试/测试用例.md", ticket_test_cases(ticket_id, meta))
    write_file(f"{folder}/测试/测试结果.md", ticket_test_result(ticket_id))
    write_file(f"{folder}/测试/截图说明.md", ticket_screenshot(ticket_id))

    write_file(f"{folder}/优化/优化说明.md", ticket_opt_readme(ticket_id, meta))
    write_file(f"{folder}/优化/优化前后对比.md", ticket_opt_compare(ticket_id))
    write_file(f"{folder}/优化/当前限制.md", ticket_limits(ticket_id, meta))

    write_file(f"{folder}/部署/requirements.txt", ticket_requirements(meta))
    write_file(f"{folder}/部署/deploy.sh", ticket_deploy_sh(ticket_id, meta))
    write_file(f"{folder}/部署/部署文档.md", ticket_deploy_doc(ticket_id, meta))


def main() -> None:
    write_file("README.md", ROOT_README)
    for relative_path, content in NON_PRIORITY_FILES.items():
        write_file(relative_path, content)
    for ticket_id, meta in TICKETS.items():
        scaffold_ticket(ticket_id, meta)


if __name__ == "__main__":
    main()
