from __future__ import annotations

# 工单15: 技术图纸与文本跨模态检索演示入口
import argparse
import json
import sys
import tempfile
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
    parser.add_argument("--output-dir", help="图片抽取输出目录；不传时使用系统临时目录")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    llm_client = MockLLMClient(vector_dim=load_settings().vector_dim)
    with tempfile.TemporaryDirectory(prefix="rag_ticket15_") as temp_dir:
        output_dir = args.output_dir or temp_dir
        rows = build_cross_modal_records(args.pdf, output_dir, llm_client=llm_client)
    if args.dry_run:
        print(json.dumps({"records": len(rows), "sample": rows[:2]}, ensure_ascii=False, indent=2))
        return
    ingest_cross_modal_records(args.collection, rows, drop_existing=True)
    queries = args.query or [
        "武汉力源信息技术股份有限公司组织结构图中，销售部有几个部门构成，其中大客户销售部有几个销售处构成？",
        "2008年中国IC市场应用结构与增长图中，增长率最快的是哪个行业？负增长的是哪个行业？",
    ]
    results = {query: query_cross_modal(args.collection, query, llm_client=llm_client) for query in queries}
    print(json.dumps({"inserted": len(rows), "queries": results}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
