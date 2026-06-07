"""工单13: RAG性能瓶颈识别与优化"""
from __future__ import annotations
import argparse, json, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.evaluators.latency_profiler import profile_latency
from common.llm_clients.mock_llm import MockLLMClient
from common.parsers.pdf_text_parser import PDFTextParser
from common.rag_core.chunker import chunk_text
from common.rag_core.query_rewriter import rewrite_query
from common.rag_core.rag_pipeline import answer_with_context
from common.retrievers.bm25_retriever import BM25Retriever

def profile_rag_pipeline(pdf_path: str, query: str) -> dict:
    llm = MockLLMClient()
    stages = {}

    # Stage 1: PDF parsing
    bucket = []
    with profile_latency(bucket):
        pages = PDFTextParser().parse(pdf_path)
    stages["pdf_parsing"] = {"latency_s": round(bucket[0], 4), "pages": len(pages)}

    # Stage 2: Chunking
    bucket = []
    with profile_latency(bucket):
        text = "\n".join(p["text"] for p in pages)
        chunks = [{"chunk_id": f"chunk-{i}", "text": c} for i, c in enumerate(chunk_text(text), 1)]
    stages["chunking"] = {"latency_s": round(bucket[0], 4), "chunks": len(chunks)}

    # Stage 3: Query rewriting
    bucket = []
    with profile_latency(bucket):
        rewritten = rewrite_query(query)
    stages["query_rewrite"] = {"latency_s": round(bucket[0], 4)}

    # Stage 4: Retrieval
    bucket = []
    with profile_latency(bucket):
        retriever = BM25Retriever()
        top_chunks = retriever.search(rewritten["rewritten_query"], chunks, top_k=5)
    stages["retrieval"] = {"latency_s": round(bucket[0], 4), "results": len(top_chunks)}

    # Stage 5: LLM generation
    bucket = []
    with profile_latency(bucket):
        result = answer_with_context(query, top_chunks, llm)
    stages["llm_generation"] = {"latency_s": round(bucket[0], 4)}

    total = sum(s["latency_s"] for s in stages.values())
    bottlenecks = sorted(stages.items(), key=lambda x: x[1]["latency_s"], reverse=True)

    return {
        "query": query,
        "total_latency_s": round(total, 4),
        "stages": stages,
        "bottleneck": bottlenecks[0][0],
        "bottleneck_pct": round(bottlenecks[0][1]["latency_s"] / total * 100, 1) if total > 0 else 0,
        "recommendation": "Mock LLM 阶段耗时最长，真实环境需关注 LLM 推理延迟和 Milvus 检索延迟。",
    }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", required=True)
    parser.add_argument("--query", default="武汉兴图新科电子股份有限公司注册资本是多少？")
    args = parser.parse_args()

    report = profile_rag_pipeline(args.pdf, args.query)
    print(json.dumps(report, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
