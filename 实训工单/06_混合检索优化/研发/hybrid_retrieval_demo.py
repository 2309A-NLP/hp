"""工单06: 混合检索 - 向量+BM25+RRF融合"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.llm_clients.mock_llm import MockLLMClient
from common.parsers.pdf_text_parser import PDFTextParser
from common.rag_core.chunker import chunk_text
from common.retrievers.bm25_retriever import BM25Retriever
from common.retrievers.hybrid_retriever import reciprocal_rank_fusion
from common.retrievers.reranker import OverlapReranker

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", required=True)
    parser.add_argument("--query", default="武汉兴图新科电子股份有限公司注册资本是多少？")
    args = parser.parse_args()

    pages = PDFTextParser().parse(args.pdf)
    text = "\n".join(p["text"] for p in pages)
    chunks = [{"chunk_id": f"chunk-{i}", "text": c} for i, c in enumerate(chunk_text(text), 1)]

    llm = MockLLMClient()
    bm25 = BM25Retriever()
    reranker = OverlapReranker()

    # BM25 retrieval
    bm25_results = bm25.search(args.query, chunks, top_k=10)
    # Simulate vector retrieval (using mock vectors for demo)
    vectors = llm.embed_texts([args.query])
    query_vec = vectors[0]
    scored = []
    for chunk in chunks:
        chunk_vec = llm.embed_texts([chunk["text"]])[0]
        sim = sum(a * b for a, b in zip(query_vec, chunk_vec))
        scored.append({**chunk, "vector_score": round(sim, 6)})
    vector_results = sorted(scored, key=lambda x: x["vector_score"], reverse=True)[:10]

    # RRF fusion
    fused = reciprocal_rank_fusion([bm25_results, vector_results], top_k=5)
    # Rerank
    reranked = reranker.rerank(args.query, fused)

    report = {
        "query": args.query,
        "strategy": "hybrid_bm25_vector_rrf_rerank",
        "bm25_top3": [{"chunk_id": c["chunk_id"], "score": c["bm25_score"]} for c in bm25_results[:3]],
        "vector_top3": [{"chunk_id": c["chunk_id"], "score": c["vector_score"]} for c in vector_results[:3]],
        "fused_top3": [{"chunk_id": c["chunk_id"], "rrf_score": round(c["rrf_score"], 6)} for c in fused[:3]],
        "reranked_top3": [{"chunk_id": c["chunk_id"], "rerank_score": c["rerank_score"]} for c in reranked[:3]],
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
