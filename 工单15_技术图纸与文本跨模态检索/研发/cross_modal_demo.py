from __future__ import annotations

# 工单15: 技术图纸与文本跨模态检索演示入口

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.llm_clients.mock_llm import MockLLMClient
from common.utils.config import load_settings
from 工单15_技术图纸与文本跨模态检索.研发.cross_modal_pipeline import (
    build_cross_modal_records,
    ingest_cross_modal_records,
    query_cross_modal,
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", required=True)
    parser.add_argument("--collection", default="rag_ticket15_cross_modal")
    parser.add_argument("--query", action="append", default=[])
    parser.add_argument("--output-dir", default=str(ROOT / "tmp" / "ticket15_images"))
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    llm_client = MockLLMClient(vector_dim=load_settings().vector_dim)
    rows = build_cross_modal_records(args.pdf, args.output_dir, llm_client=llm_client)
    if args.dry_run:
        print(json.dumps({"records": len(rows), "sample": rows[:2]}, ensure_ascii=False, indent=2))
        return
    ingest_cross_modal_records(args.collection, rows, drop_existing=True)
    queries = args.query or ["图号 页码 图注", "图像内容解析及检索优化", "任务描述"]
    results = {query: query_cross_modal(args.collection, query, llm_client=llm_client) for query in queries}
    print(json.dumps({"inserted": len(rows), "queries": results}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
