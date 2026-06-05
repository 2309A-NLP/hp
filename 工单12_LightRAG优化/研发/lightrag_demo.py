from __future__ import annotations

# 工单12: LightRAG 检索演示

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.llm_clients.mock_llm import MockLLMClient
from common.parsers.pdf_text_parser import PDFTextParser
from common.rag_core.chunker import chunk_text
from common.retrievers.bm25_retriever import BM25Retriever
from common.retrievers.lightrag_retriever import LightRAGRetriever
from common.utils.file_utils import dump_json
from 工单12_LightRAG优化.研发.build_knowledge_graph import extract_entities_and_relations


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--document", required=True)
    parser.add_argument("--query", default="系统优化")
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
        "embedding_note": "本演示突出图结构增强逻辑，Milvus 联调请接入实体/文档向量入库脚本。",
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.output:
        dump_json(args.output, report)


if __name__ == "__main__":
    main()
