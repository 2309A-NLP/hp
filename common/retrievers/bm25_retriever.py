from __future__ import annotations

import math


class BM25Retriever:
    def search(self, query: str, documents: list[dict], top_k: int = 5) -> list[dict]:
        query_terms = query.lower().split()
        scored: list[dict] = []
        for document in documents:
            text = document.get("text", "").lower()
            score = sum(math.log(text.count(term) + 1.0) for term in query_terms)
            scored.append({**document, "bm25_score": round(score, 6)})
        return sorted(scored, key=lambda item: item["bm25_score"], reverse=True)[:top_k]
