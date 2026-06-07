from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from build_knowledge_graph import extract_entities_and_relations
from common.llm_clients.mock_llm import MockLLMClient
from common.parsers.pdf_text_parser import PDFTextParser
from common.rag_core.chunker import chunk_text
from common.retrievers.bm25_retriever import BM25Retriever
from common.retrievers.lightrag_retriever import LightRAGRetriever
from common.utils.file_utils import dump_json


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--document", required=True)
    parser.add_argument("--query", default="system optimization")
    parser.add_argument("--output", default="")
    args = parser.parse_args()

    document_path = Path(args.document)
    if document_path.suffix.lower() == ".pdf":
        pages = PDFTextParser().parse(document_path)
        text = "\n".join(page["text"] for page in pages)
    else:
        text = document_path.read_text(encoding="utf-8-sig")

    chunks = [{"chunk_id": f"chunk-{index}", "text": chunk} for index, chunk in enumerate(chunk_text(text), start=1)]
    graph = extract_entities_and_relations(text)
    low_high = LightRAGRetriever().search(args.query, graph)
    plain = BM25Retriever().search(args.query, chunks, top_k=3)
    report = {
        "query": args.query,
        "plain_rag_top_chunks": plain,
        "lightrag_entity_hits": low_high["entity_hits"],
        "lightrag_topic_hits": low_high["topic_hits"],
        "embedding_note": "This demo focuses on graph-enhanced retrieval logic. Milvus-backed vector ingestion can be added later.",
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.output:
        dump_json(args.output, report)


if __name__ == "__main__":
    main()
