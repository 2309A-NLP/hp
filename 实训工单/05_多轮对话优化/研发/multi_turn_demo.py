"""工单05: Query理解优化 - 多轮对话演示"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.llm_clients.mock_llm import MockLLMClient
from common.parsers.pdf_text_parser import PDFTextParser
from common.rag_core.chunker import chunk_text
from common.rag_core.rag_pipeline import answer_with_context
from common.rag_core.query_rewriter import rewrite_query
from common.retrievers.bm25_retriever import BM25Retriever

class MultiTurnSession:
    def __init__(self, chunks, retriever, llm):
        self.chunks = chunks
        self.retriever = retriever
        self.llm = llm
        self.history = []
        self.current_entity = ""

    def ask(self, question: str) -> dict:
        rewritten = rewrite_query(question)
        # Entity tracking: if question uses pronouns, inject current entity
        query = rewritten["rewritten_query"]
        for pronoun in ["他", "她", "它", "该公司", "这个公司"]:
            if pronoun in query and self.current_entity:
                query = query.replace(pronoun, self.current_entity)
                break
        top_chunks = self.retriever.search(query, self.chunks, top_k=5)
        result = answer_with_context(question, top_chunks, self.llm)
        # Update entity tracking
        for entity in ["武汉兴图新科电子股份有限公司", "武汉力源信息技术股份有限公司"]:
            if entity in question:
                self.current_entity = entity
                break
        # Also check if "那...呢" pattern implies entity switch
        if "那" in question and "呢" in question:
            for entity in ["武汉力源信息技术股份有限公司", "武汉兴图新科电子股份有限公司"]:
                if entity in question:
                    self.current_entity = entity
                    break
        self.history.append({"question": question, "answer": result["answer"]})
        return result

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", required=True)
    args = parser.parse_args()

    pages = PDFTextParser().parse(args.pdf)
    text = "\n".join(p["text"] for p in pages)
    chunks = [{"chunk_id": f"chunk-{i}", "text": c} for i, c in enumerate(chunk_text(text), 1)]
    retriever = BM25Retriever()
    llm = MockLLMClient()

    session = MultiTurnSession(chunks, retriever, llm)
    questions = [
        "报告期内，武汉兴图新科电子股份有限公司来自军用领域的收入分别是多少？",
        "他参与的哪个工程荣获了国家科技进步一等奖？",
        "这个公司的法定代表人是谁？",
        "那武汉力源信息技术股份有限公司呢？",
        "武汉力源信息技术股份有限公司组织结构图中，哪个销售部的销售处最多？有哪些销售处？",
    ]
    results = []
    for q in questions:
        r = session.ask(q)
        results.append({"question": q, "answer": r["answer"], "top_score": r["contexts"][0].get("bm25_score") if r["contexts"] else 0})
    
    report = {"session_type": "multi_turn", "turns": len(results), "current_entity": session.current_entity, "results": results}
    print(json.dumps(report, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
