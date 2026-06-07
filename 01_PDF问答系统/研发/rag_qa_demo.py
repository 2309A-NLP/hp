"""工单01: 基于PDF文档的问答系统 - RAG问答演示"""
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
from common.rag_core.query_rewriter import rewrite_query

QUESTIONS = [
    {"id": 260, "question": "报告期内，武汉兴图新科电子股份有限公司来自军用领域的收入分别是多少？"},
    {"id": 95, "question": "武汉兴图新科电子股份有限公司参与制定了哪个技术标准？"},
    {"id": 33, "question": "报告期内，武汉兴图新科电子股份有限公司来自军用领域的收入占主营业务收入的比重分别是多少？"},
    {"id": 34, "question": "根据武汉兴图新科电子股份有限公司招股意向书，电子信息行业的上游涉及哪些企业？"},
    {"id": 957, "question": "武汉兴图新科电子股份有限公司在哪个领域已经成为重要供应商？"},
    {"id": 793, "question": "根据武汉兴图新科电子股份有限公司招股意向书，电子信息行业的下游主要包括哪些行业？"},
    {"id": 795, "question": "武汉兴图新科电子股份有限公司参与的哪个工程荣获了国家科技进步一等奖？"},
    {"id": 543, "question": "武汉兴图新科电子股份有限公司注册资本是多少？"},
    {"id": 531, "question": "武汉兴图新科电子股份有限公司法定代表人是谁？"},
    {"id": 207, "question": "武汉兴图新科电子股份有限公司计划使用本次发行募集资金的多少用于补充流动资金？"},
]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", required=True)
    parser.add_argument("--output", default="")
    args = parser.parse_args()

    llm = MockLLMClient()
    pages = PDFTextParser().parse(args.pdf)
    text = "\n".join(p["text"] for p in pages)
    chunks = [{"chunk_id": f"chunk-{i}", "text": c} for i, c in enumerate(chunk_text(text), 1)]
    retriever = BM25Retriever()

    results = []
    for q in QUESTIONS:
        t0 = time.perf_counter()
        rewritten = rewrite_query(q["question"])
        top_chunks = retriever.search(rewritten["rewritten_query"], chunks, top_k=5)
        answer_result = answer_with_context(q["question"], top_chunks, llm)
        latency = time.perf_counter() - t0
        results.append({
            "id": q["id"], "question": q["question"],
            "answer": answer_result["answer"],
            "top_chunks": [{"chunk_id": c["chunk_id"], "score": c.get("bm25_score")} for c in top_chunks[:3]],
            "latency_s": round(latency, 4),
        })

    report = {"pdf": str(args.pdf), "total_pages": len(pages), "total_chunks": len(chunks), "results": results}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.output:
        Path(args.output).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

if __name__ == "__main__":
    main()
