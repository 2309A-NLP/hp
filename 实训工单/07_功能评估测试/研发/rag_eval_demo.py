"""工单07: 功能测试及评估 - RAG检索结果评估"""
from __future__ import annotations
import argparse, json, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.llm_clients.mock_llm import MockLLMClient
from common.parsers.pdf_text_parser import PDFTextParser
from common.rag_core.chunker import chunk_text
from common.rag_core.rag_pipeline import answer_with_context
from common.retrievers.bm25_retriever import BM25Retriever

QUESTIONS = [
    {"id": 1, "question": "武汉兴图新科电子股份有限公司注册资本是多少？"},
    {"id": 2, "question": "武汉兴图新科电子股份有限公司法定代表人是谁？"},
    {"id": 3, "question": "电子信息行业的上游涉及哪些企业？"},
    {"id": 4, "question": "电子信息行业的下游主要包括哪些行业？"},
    {"id": 5, "question": "武汉兴图新科电子股份有限公司参与制定了哪个技术标准？"},
    {"id": 6, "question": "报告期内来自军用领域的收入分别是多少？"},
    {"id": 7, "question": "武汉兴图新科电子股份有限公司在哪个领域已经成为重要供应商？"},
    {"id": 8, "question": "哪个工程荣获了国家科技进步一等奖？"},
    {"id": 9, "question": "计划使用多少募集资金补充流动资金？"},
    {"id": 10, "question": "军用领域收入占主营业务收入的比重分别是多少？"},
]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", required=True)
    args = parser.parse_args()

    llm = MockLLMClient()
    pages = PDFTextParser().parse(args.pdf)
    text = "\n".join(p["text"] for p in pages)
    chunks = [{"chunk_id": f"chunk-{i}", "text": c} for i, c in enumerate(chunk_text(text), 1)]
    retriever = BM25Retriever()

    results = []
    total_latency = 0
    for q in QUESTIONS:
        t0 = time.perf_counter()
        top = retriever.search(q["question"], chunks, top_k=5)
        answer_result = answer_with_context(q["question"], top, llm)
        latency = time.perf_counter() - t0
        total_latency += latency
        has_hit = any(c.get("bm25_score", 0) > 0 for c in top[:3])
        results.append({
            "id": q["id"], "question": q["question"],
            "answer": answer_result["answer"][:200],
            "top3_scores": [c.get("bm25_score", 0) for c in top[:3]],
            "has_relevant_hit": has_hit,
            "latency_s": round(latency, 4),
        })

    hit_count = sum(1 for r in results if r["has_relevant_hit"])
    report = {
        "evaluation": "工单07 功能测试及评估",
        "pdf": str(args.pdf),
        "total_questions": len(results),
        "hit_count": hit_count,
        "hit_rate": round(hit_count / len(results), 4),
        "avg_latency_s": round(total_latency / len(results), 4),
        "results": results,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
