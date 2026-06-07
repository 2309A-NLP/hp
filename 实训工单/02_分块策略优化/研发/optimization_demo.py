"""工单02: PDF问答系统优化 - 分块策略对比"""
from __future__ import annotations
import argparse, json, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.llm_clients.mock_llm import MockLLMClient
from common.parsers.pdf_text_parser import PDFTextParser
from common.rag_core.chunker import chunk_text
from common.retrievers.bm25_retriever import BM25Retriever

def evaluate_config(pages, questions, chunk_size, overlap):
    text = "\n".join(p["text"] for p in pages)
    chunks = [{"chunk_id": f"chunk-{i}", "text": c} for i, c in enumerate(chunk_text(text, chunk_size=chunk_size, overlap=overlap), 1)]
    retriever = BM25Retriever()
    hits = 0
    for q in questions:
        top = retriever.search(q["question"], chunks, top_k=5)
        if top and top[0].get("bm25_score", 0) > 0:
            hits += 1
    return {"chunk_size": chunk_size, "overlap": overlap, "total_chunks": len(chunks), "hit_rate": round(hits / len(questions), 4) if questions else 0}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", required=True)
    args = parser.parse_args()

    pages = PDFTextParser().parse(args.pdf)
    questions = [
        {"question": "武汉兴图新科电子股份有限公司注册资本是多少？"},
        {"question": "武汉兴图新科电子股份有限公司法定代表人是谁？"},
        {"question": "电子信息行业的上游涉及哪些企业？"},
    ]

    configs = [
        (300, 50), (500, 80), (800, 100), (1000, 150),
    ]
    results = []
    for cs, ov in configs:
        r = evaluate_config(pages, questions, cs, ov)
        results.append(r)

    report = {"optimization": "chunk_size_comparison", "results": results}
    print(json.dumps(report, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
