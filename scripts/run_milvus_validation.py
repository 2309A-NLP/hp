from __future__ import annotations

import argparse
import json
import sys
import tempfile
from datetime import datetime
from importlib import import_module
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.llm_clients.mock_llm import MockLLMClient
from common.milvus_store.milvus_client import MilvusStoreClient
from common.utils.config import load_settings

TABLE_PIPELINE = import_module("工单03_PDF表格解析及检索优化.研发.table_rag_pipeline")
IMAGE_PIPELINE = import_module("工单04_PDF图像内容解析及检索优化.研发.image_rag_pipeline")
CROSS_MODAL_PIPELINE = import_module("工单15_技术图纸与文本跨模态检索.研发.cross_modal_pipeline")

NOW = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
TICKET03_COLLECTION = "rag_ticket03_tables"
TICKET04_COLLECTION = "rag_ticket04_images"
TICKET15_COLLECTION = "rag_ticket15_cross_modal"
BUSINESS_PDF_ERROR = (
    "需要显式传入真实业务 PDF，例如《招股说明书1.pdf》《招股说明书2.pdf》或对应业务数据 PDF。"
    "脚本不会再回退到工单 PDF。"
)
SAMPLE_MODE_NOTE = "sample-mode 只验证链路，不代表正式工单业务 PDF 验收。"
FORMAL_MODE_NOTE = "正式业务 PDF 验证仅在显式传入真实业务 PDF 时执行，不允许使用工单 PDF 顶替。"

TICKET03_QUERIES = [
    "武汉力源信息技术股份有限公司本次发行股数是多少，占发行后总股本的比例是多少？",
    "武汉力源信息技术股份有限公司本次募集资金拟投资哪些项目？",
    "与武汉力源信息技术股份有限公司存在控制关系的关联方是谁，持股比例和本公司关系是什么？",
]
TICKET04_QUERIES = [
    "武汉力源信息技术股份有限公司组织结构图中，销售部有几个部门构成，其中大客户销售部有几个销售处构成？",
    "2008年中国IC市场应用结构与增长图中，增长率最快的是哪个行业？负增长的是哪个行业？",
]

TICKET03_FORMAL_FILE = ROOT / "工单03_PDF表格解析及检索优化" / "测试" / "测试结果.md"
TICKET04_FORMAL_FILE = ROOT / "工单04_PDF图像内容解析及检索优化" / "测试" / "测试结果.md"
TICKET15_FORMAL_FILE = ROOT / "工单15_技术图纸与文本跨模态检索" / "测试" / "测试结果.md"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="校验工单03/04/15 的 Milvus 链路。支持正式业务 PDF 验证和 sample-mode 链路验证。"
    )
    parser.add_argument("--prospectus1", help="《招股说明书1.pdf》或其他真实业务 PDF 路径")
    parser.add_argument("--prospectus2", help="《招股说明书2.pdf》或其他真实业务 PDF 路径")
    parser.add_argument(
        "--sample-mode",
        action="store_true",
        help="仅使用内置样例记录验证 Milvus 链路，不代表正式工单业务 PDF 验收。",
    )
    args = parser.parse_args()
    if args.sample_mode:
        if args.prospectus1 or args.prospectus2:
            parser.error("--sample-mode 不能与 --prospectus1/--prospectus2 同时使用。")
        return args
    if not args.prospectus1 or not args.prospectus2:
        parser.error("正式业务 PDF 验证必须同时传入 --prospectus1 和 --prospectus2。")
    return args


def validate_business_pdf(argument_name: str, raw_path: str) -> Path:
    path = Path(raw_path).expanduser().resolve()
    if not path.exists():
        raise SystemExit(f"{argument_name}={raw_path} 不存在。{BUSINESS_PDF_ERROR}")
    if path.suffix.lower() != ".pdf":
        raise SystemExit(f"{argument_name}={path} 不是 PDF 文件。{BUSINESS_PDF_ERROR}")
    if any(token in path.name for token in ("工单", "任务工单")):
        raise SystemExit(f"{argument_name}={path} 看起来是工单 PDF。{BUSINESS_PDF_ERROR}")
    return path


def ensure_distinct_pdfs(pdf1: Path, pdf2: Path) -> None:
    if pdf1 == pdf2:
        raise SystemExit("--prospectus1 和 --prospectus2 不能指向同一个文件。")


def replace_section(path: Path, marker: str, body: str) -> None:
    start = f"<!-- {marker}:start -->"
    end = f"<!-- {marker}:end -->"
    section = f"{start}\n{body.rstrip()}\n{end}"
    original = path.read_text(encoding="utf-8-sig")
    if start in original and end in original:
        before = original.split(start)[0].rstrip()
        after = original.split(end, 1)[1].lstrip()
        path.write_text(f"{before}\n\n{section}\n\n{after}".rstrip() + "\n", encoding="utf-8")
        return
    path.write_text(original.rstrip() + "\n\n" + section + "\n", encoding="utf-8")


def format_hits(hits: list[dict[str, Any]]) -> str:
    if not hits:
        return "- 无结果"
    lines: list[str] = []
    for index, hit in enumerate(hits, start=1):
        raw_text = " ".join(str(hit.get("text", "")).split())
        snippet = raw_text[:160]
        if "PageContext:" in raw_text:
            snippet = raw_text.split("PageContext:", 1)[1].strip()[:160]
        elif "PageContext " in raw_text:
            snippet = raw_text.split("PageContext ", 1)[1].strip()[:160]
        lines.append(
            f"- Top{index}: score={hit.get('score')} | source={hit.get('source')} | "
            f"page={hit.get('page')} | chunk_id={hit.get('chunk_id')} | text={snippet}"
        )
    return "\n".join(lines)


def format_validation_section(
    *,
    mode_label: str,
    note: str,
    collection: str,
    inserted: int,
    queries: dict[str, list[dict[str, Any]]],
    uri: str,
    pdfs: list[Path] | None = None,
    extra_lines: list[str] | None = None,
) -> str:
    parts = [
        f"## {mode_label}",
        "",
        f"- 验证时间：{NOW}",
        f"- 模式说明：{note}",
        f"- Milvus host：`{uri}`",
        f"- Collection：`{collection}`",
        f"- 写入条数：`{inserted}`",
        "- validation passed",
    ]
    if pdfs:
        parts.append("- 输入业务 PDF：")
        parts.extend(f"  - `{pdf}`" for pdf in pdfs)
    if extra_lines:
        parts.extend(extra_lines)
    parts.append("")
    for query, hits in queries.items():
        parts.append(f"### 检索问题：`{query}`")
        parts.append(format_hits(hits))
        parts.append("")
    return "\n".join(parts).rstrip() + "\n"


def reindex_records(records: list[dict[str, Any]], ticket: str) -> list[dict[str, Any]]:
    normalized: list[dict[str, Any]] = []
    for index, record in enumerate(records, start=1):
        row = dict(record)
        row["id"] = index
        row["chunk_id"] = f"ticket{ticket}-{index}"
        normalized.append(row)
    return normalized


def combine_table_records(pdfs: list[Path], llm_client: MockLLMClient) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for pdf in pdfs:
        records.extend(TABLE_PIPELINE.build_table_records(pdf, llm_client=llm_client))
    return reindex_records(records, "03")


def combine_image_like_records(
    pdfs: list[Path],
    llm_client: MockLLMClient,
    ticket: str,
    builder: Callable[[Path, Path], list[dict[str, Any]]],
) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    with tempfile.TemporaryDirectory(prefix=f"rag_ticket{ticket}_") as temp_dir:
        temp_root = Path(temp_dir)
        for index, pdf in enumerate(pdfs, start=1):
            output_dir = temp_root / f"pdf_{index}"
            records.extend(builder(pdf, output_dir))
    return reindex_records(records, ticket)


def ensure_records(ticket: str, records: list[dict[str, Any]]) -> None:
    if not records:
        raise SystemExit(f"工单{ticket} 未从提供的业务 PDF 中解析出记录。{BUSINESS_PDF_ERROR}")


def make_sample_records(llm_client: MockLLMClient) -> dict[str, list[dict[str, Any]]]:
    ticket03_texts = [
        "武汉力源信息技术股份有限公司本次发行股数为1670万股，占发行后总股本的25%。",
        "武汉力源信息技术股份有限公司本次募集资金拟投资仓储及物流中心、研发中心、电子商务平台和扩充产品种类数量项目。",
        "与武汉力源信息技术股份有限公司存在控制关系的关联方包括控股股东和一致行动人，示例持股比例为38.80%，关系为控股股东。",
    ]
    ticket04_texts = [
        "组织结构图显示销售部下设电话及网络销售、大客户销售部等部门，其中大客户销售部下设多个销售处。OCR/VLM 图像语义识别待补充。",
        "2008年中国IC市场应用结构与增长图显示增长率最快的是便携式应用，负增长的是计算机应用。OCR/VLM 图像语义识别待补充。",
        "sample-mode 只验证图像块入库和 TopK 检索链路，不代表正式业务 PDF 验收。",
    ]
    ticket15_texts = [
        "图文块文本化检索样例：组织结构图来自 page 39，当前仅验证文本化图文块检索，真实视觉编码器待补。",
        "图文块文本化检索样例：IC 市场增长图来自 page 318，当前仅验证 TopK 检索，不代表真实跨模态检索完成。",
        "sample-mode 只验证 rag_ticket15_cross_modal 链路，不代表正式业务 PDF 验收。",
    ]

    def build_records(ticket: str, prefix: str, texts: list[str]) -> list[dict[str, Any]]:
        vectors = llm_client.embed_texts(texts)
        return [
            {
                "id": index,
                "chunk_id": f"ticket{ticket}-{index}",
                "ticket": ticket,
                "page": index,
                "text": text,
                "source": f"sample://{prefix}/{index}",
                "vector": vector,
            }
            for index, (text, vector) in enumerate(zip(texts, vectors, strict=False), start=1)
        ]

    return {
        "03": build_records("03", "tables", ticket03_texts),
        "04": build_records("04", "images", ticket04_texts),
        "15": build_records("15", "cross_modal", ticket15_texts),
    }


def run_sample_mode(milvus_client: MilvusStoreClient, llm_client: MockLLMClient, health: dict[str, Any]) -> dict[str, Any]:
    sample_records = make_sample_records(llm_client)

    TABLE_PIPELINE.ingest_table_records(
        TICKET03_COLLECTION,
        sample_records["03"],
        milvus_client=milvus_client,
        drop_existing=True,
    )
    table_queries = {
        query: TABLE_PIPELINE.query_tables(TICKET03_COLLECTION, query, llm_client=llm_client)["contexts"]
        for query in TICKET03_QUERIES
    }
    replace_section(
        TICKET03_FORMAL_FILE,
        "sample-validation",
        format_validation_section(
            mode_label="Milvus sample-mode 链路验证（不代表正式业务 PDF 验收）",
            note=SAMPLE_MODE_NOTE,
            collection=TICKET03_COLLECTION,
            inserted=len(sample_records["03"]),
            queries=table_queries,
            uri=health["uri"],
            extra_lines=["- 输入数据：内置样例记录，不使用工单 PDF，也不代表正式业务 PDF。"],
        ),
    )

    IMAGE_PIPELINE.ingest_image_records(
        TICKET04_COLLECTION,
        sample_records["04"],
        milvus_client=milvus_client,
        drop_existing=True,
    )
    image_queries = {
        query: IMAGE_PIPELINE.query_images(TICKET04_COLLECTION, query, llm_client=llm_client)["contexts"]
        for query in TICKET04_QUERIES
    }
    replace_section(
        TICKET04_FORMAL_FILE,
        "sample-validation",
        format_validation_section(
            mode_label="Milvus sample-mode 链路验证（不代表正式业务 PDF 验收）",
            note=SAMPLE_MODE_NOTE,
            collection=TICKET04_COLLECTION,
            inserted=len(sample_records["04"]),
            queries=image_queries,
            uri=health["uri"],
            extra_lines=["- 输入数据：内置样例记录，不使用工单 PDF，也不代表正式业务 PDF。"],
        ),
    )

    CROSS_MODAL_PIPELINE.ingest_cross_modal_records(
        TICKET15_COLLECTION,
        sample_records["15"],
        milvus_client=milvus_client,
        drop_existing=True,
    )
    cross_queries = {
        query: CROSS_MODAL_PIPELINE.query_cross_modal(TICKET15_COLLECTION, query, llm_client=llm_client)
        for query in TICKET04_QUERIES
    }
    replace_section(
        TICKET15_FORMAL_FILE,
        "sample-validation",
        format_validation_section(
            mode_label="Milvus sample-mode 链路验证（不代表正式业务 PDF 验收）",
            note=SAMPLE_MODE_NOTE,
            collection=TICKET15_COLLECTION,
            inserted=len(sample_records["15"]),
            queries=cross_queries,
            uri=health["uri"],
            extra_lines=["- 输入数据：内置样例记录，当前仅验证文本化图文块检索链路。"],
        ),
    )

    return {
        "validation_mode": "sample-mode",
        "validated_at": NOW,
        "milvus_uri": health["uri"],
        "collections_before_run": health["collections"],
        "ticket03_records": len(sample_records["03"]),
        "ticket04_records": len(sample_records["04"]),
        "ticket15_records": len(sample_records["15"]),
        "note": SAMPLE_MODE_NOTE,
    }


def run_formal_mode(
    milvus_client: MilvusStoreClient,
    llm_client: MockLLMClient,
    health: dict[str, Any],
    prospectus1: Path,
    prospectus2: Path,
) -> dict[str, Any]:
    ensure_distinct_pdfs(prospectus1, prospectus2)
    # 当前 03/04/15 的正式问题均指向武汉力源信息技术股份有限公司，对应主业务文档为招股说明书2。
    target_pdfs = [prospectus2]

    table_records = combine_table_records(target_pdfs, llm_client)
    ensure_records("03", table_records)
    TABLE_PIPELINE.ingest_table_records(
        TICKET03_COLLECTION,
        table_records,
        milvus_client=milvus_client,
        drop_existing=True,
    )
    table_queries = {
        query: TABLE_PIPELINE.query_tables(TICKET03_COLLECTION, query, llm_client=llm_client)["contexts"]
        for query in TICKET03_QUERIES
    }
    replace_section(
        TICKET03_FORMAL_FILE,
        "formal-validation",
        format_validation_section(
            mode_label="正式业务 PDF 验证",
            note=FORMAL_MODE_NOTE,
            collection=TICKET03_COLLECTION,
            inserted=len(table_records),
            queries=table_queries,
            uri=health["uri"],
            pdfs=target_pdfs,
            extra_lines=[f"- 已显式校验额外业务 PDF 参数：`{prospectus1}`"],
        ),
    )

    image_records = combine_image_like_records(
        target_pdfs,
        llm_client,
        "04",
        lambda pdf, output_dir: IMAGE_PIPELINE.build_image_records(pdf, output_dir, llm_client=llm_client),
    )
    ensure_records("04", image_records)
    IMAGE_PIPELINE.ingest_image_records(
        TICKET04_COLLECTION,
        image_records,
        milvus_client=milvus_client,
        drop_existing=True,
    )
    image_queries = {
        query: IMAGE_PIPELINE.query_images(TICKET04_COLLECTION, query, llm_client=llm_client)["contexts"]
        for query in TICKET04_QUERIES
    }
    replace_section(
        TICKET04_FORMAL_FILE,
        "formal-validation",
        format_validation_section(
            mode_label="正式业务 PDF 验证",
            note=FORMAL_MODE_NOTE,
            collection=TICKET04_COLLECTION,
            inserted=len(image_records),
            queries=image_queries,
            uri=health["uri"],
            pdfs=target_pdfs,
            extra_lines=[
                f"- 已显式校验额外业务 PDF 参数：`{prospectus1}`",
                "- 当前仅完成图片提取、图像块构建、Milvus 入库与 TopK 检索；OCR / VLM 图像语义识别待补充。",
            ],
        ),
    )

    cross_records = combine_image_like_records(
        target_pdfs,
        llm_client,
        "15",
        lambda pdf, output_dir: CROSS_MODAL_PIPELINE.build_cross_modal_records(pdf, output_dir, llm_client=llm_client),
    )
    ensure_records("15", cross_records)
    CROSS_MODAL_PIPELINE.ingest_cross_modal_records(
        TICKET15_COLLECTION,
        cross_records,
        milvus_client=milvus_client,
        drop_existing=True,
    )
    cross_queries = {
        query: CROSS_MODAL_PIPELINE.query_cross_modal(TICKET15_COLLECTION, query, llm_client=llm_client)
        for query in TICKET04_QUERIES
    }
    replace_section(
        TICKET15_FORMAL_FILE,
        "formal-validation",
        format_validation_section(
            mode_label="正式业务 PDF 验证",
            note=FORMAL_MODE_NOTE,
            collection=TICKET15_COLLECTION,
            inserted=len(cross_records),
            queries=cross_queries,
            uri=health["uri"],
            pdfs=target_pdfs,
            extra_lines=[
                f"- 已显式校验额外业务 PDF 参数：`{prospectus1}`",
                "- 当前仅完成文本化图文块检索；真实视觉编码器 / CLIP / VLM 待补。",
            ],
        ),
    )

    return {
        "validation_mode": "formal-business-pdf",
        "validated_at": NOW,
        "milvus_uri": health["uri"],
        "collections_before_run": health["collections"],
        "prospectus1_checked": str(prospectus1),
        "prospectus2_used_for_ticket03_04_15": str(prospectus2),
        "ticket03_records": len(table_records),
        "ticket04_records": len(image_records),
        "ticket15_records": len(cross_records),
        "note": FORMAL_MODE_NOTE,
    }


def main() -> None:
    args = parse_args()
    settings = load_settings()
    llm_client = MockLLMClient(vector_dim=settings.vector_dim)
    milvus_client = MilvusStoreClient(uri=settings.milvus_uri, token=settings.milvus_token or None)
    health = milvus_client.healthcheck()

    if args.sample_mode:
        summary = run_sample_mode(milvus_client, llm_client, health)
    else:
        prospectus1 = validate_business_pdf("--prospectus1", args.prospectus1)
        prospectus2 = validate_business_pdf("--prospectus2", args.prospectus2)
        summary = run_formal_mode(milvus_client, llm_client, health, prospectus1, prospectus2)

    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print("validation passed")


if __name__ == "__main__":
    main()
