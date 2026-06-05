from __future__ import annotations

# 工单03: PDF 表格解析及检索优化演示入口

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.llm_clients.mock_llm import MockLLMClient
from common.utils.config import load_settings
from 工单03_PDF表格解析及检索优化.研发.table_rag_pipeline import build_table_records, ingest_table_records


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", required=True)
    parser.add_argument("--collection", default="rag_ticket03_tables")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    llm_client = MockLLMClient(vector_dim=load_settings().vector_dim)
    records = build_table_records(args.pdf, llm_client=llm_client)
    summary = {"record_count": len(records), "sample_sources": [record["source"] for record in records[:3]]}
    if args.dry_run:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return
    ingest_table_records(args.collection, records)
    print(json.dumps({"status": "ingested", **summary}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
