from __future__ import annotations


class OverlapReranker:
    def rerank(self, query: str, contexts: list[dict]) -> list[dict]:
        terms = set(query.lower().split())
        reranked = []
        for context in contexts:
            overlap = len(terms.intersection(context.get("text", "").lower().split()))
            reranked.append({**context, "rerank_score": overlap})
        return sorted(reranked, key=lambda item: item["rerank_score"], reverse=True)
