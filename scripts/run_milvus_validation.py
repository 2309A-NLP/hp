from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.llm_clients.mock_llm import MockLLMClient
from common.milvus_store.milvus_client import MilvusStoreClient
from common.utils.config import load_settings
from 工单03_PDF表格解析及检索优化.研发.table_rag_pipeline import (
    build_table_records,
    ingest_table_records,
    query_tables,
)
from 工单04_PDF图像内容解析及检索优化.研发.image_rag_pipeline import (
    build_image_records,
    ingest_image_records,
    query_images,
)
from 工单15_技术图纸与文本跨模态检索.研发.cross_modal_pipeline import (
    build_cross_modal_records,
    ingest_cross_modal_records,
    query_cross_modal,
)

PDF_ROOT = ROOT.parent
NOW = datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def find_pdf(pattern: str) -> Path:
    matches = sorted(PDF_ROOT.glob(pattern))
    if not matches:
        raise FileNotFoundError(f"未找到匹配文件: {pattern}")
    return matches[0]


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


def format_hits(hits: list[dict]) -> str:
    lines: list[str] = []
    for index, hit in enumerate(hits, start=1):
        raw_text = " ".join(hit.get("text", "").split())
        if "PageContext:" in raw_text:
            snippet = raw_text.split("PageContext:", 1)[1].strip()[:160]
        elif "PageContext " in raw_text:
            snippet = raw_text.split("PageContext ", 1)[1].strip()[:160]
        else:
            snippet = raw_text[:160]
        lines.append(
            f"- Top{index}: score={hit.get('score')} | source={hit.get('source')} | "
            f"page={hit.get('page')} | chunk_id={hit.get('chunk_id')} | text={snippet}"
        )
    return "\n".join(lines) if lines else "- 无结果"


def format_ticket_section(ticket: str, collection: str, inserted: int, queries: dict[str, list[dict]], uri: str) -> str:
    commands = {
        "03": "python scripts/run_milvus_validation.py",
        "04": "python scripts/run_milvus_validation.py",
        "15": "python scripts/run_milvus_validation.py",
    }
    parts = [
        "## 真实 Milvus 联调",
        "",
        f"- 验证时间：{NOW}",
        f"- Milvus host：`{uri}`",
        f"- Collection：`{collection}`",
        f"- 写入条数：`{inserted}`",
        f"- 运行命令：`{commands[ticket]}`",
        "",
    ]
    for query, hits in queries.items():
        parts.append(f"### 查询语句：`{query}`")
        parts.append(format_hits(hits))
        parts.append("")
    parts.append("当前说明：以上结果来自真实 Milvus 入库与检索；Embedding 仍使用本地可解释哈希向量，用于上交版联调验证。")
    return "\n".join(parts).rstrip() + "\n"


def main() -> None:
    settings = load_settings()
    llm_client = MockLLMClient(vector_dim=settings.vector_dim)
    milvus_client = MilvusStoreClient(uri=settings.milvus_uri, token=settings.milvus_token or None)
    health = milvus_client.healthcheck()

    pdf03 = find_pdf("*03*.pdf")
    pdf04 = find_pdf("*04*.pdf")

    table_records = build_table_records(pdf03, llm_client=llm_client)
    ingest_table_records("rag_ticket03_tables", table_records, milvus_client=milvus_client, drop_existing=True)
    table_queries = {
        "工单编号": query_tables("rag_ticket03_tables", "工单编号", llm_client=llm_client)["contexts"],
        "任务描述": query_tables("rag_ticket03_tables", "任务描述", llm_client=llm_client)["contexts"],
        "北京八维信息集团": query_tables("rag_ticket03_tables", "北京八维信息集团", llm_client=llm_client)["contexts"],
    }
    replace_section(
        ROOT / "工单03_PDF表格解析及检索优化" / "测试" / "测试结果.md",
        "milvus-validation",
        format_ticket_section("03", "rag_ticket03_tables", len(table_records), table_queries, health["uri"]),
    )

    image_records = build_image_records(pdf04, ROOT / "tmp" / "ticket04_images", llm_client=llm_client)
    ingest_image_records("rag_ticket04_images", image_records, milvus_client=milvus_client, drop_existing=True)
    image_queries = {
        "图像内容解析及检索优化": query_images("rag_ticket04_images", "图像内容解析及检索优化", llm_client=llm_client)["contexts"],
        "任务描述": query_images("rag_ticket04_images", "任务描述", llm_client=llm_client)["contexts"],
        "北京八维信息集团": query_images("rag_ticket04_images", "北京八维信息集团", llm_client=llm_client)["contexts"],
    }
    replace_section(
        ROOT / "工单04_PDF图像内容解析及检索优化" / "测试" / "测试结果.md",
        "milvus-validation",
        format_ticket_section("04", "rag_ticket04_images", len(image_records), image_queries, health["uri"]),
    )

    cross_records = build_cross_modal_records(pdf04, ROOT / "tmp" / "ticket15_images", llm_client=llm_client)
    ingest_cross_modal_records("rag_ticket15_cross_modal", cross_records, milvus_client=milvus_client, drop_existing=True)
    cross_queries = {
        "图号 页码 图注": query_cross_modal("rag_ticket15_cross_modal", "图号 页码 图注", llm_client=llm_client),
        "图像内容解析及检索优化": query_cross_modal("rag_ticket15_cross_modal", "图像内容解析及检索优化", llm_client=llm_client),
        "任务描述 工单编号": query_cross_modal("rag_ticket15_cross_modal", "任务描述 工单编号", llm_client=llm_client),
    }
    replace_section(
        ROOT / "工单15_技术图纸与文本跨模态检索" / "测试" / "测试结果.md",
        "milvus-validation",
        format_ticket_section("15", "rag_ticket15_cross_modal", len(cross_records), cross_queries, health["uri"]),
    )

    summary = {
        "validated_at": NOW,
        "milvus_uri": health["uri"],
        "collections_before_run": health["collections"],
        "ticket03_records": len(table_records),
        "ticket04_records": len(image_records),
        "ticket15_records": len(cross_records),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
