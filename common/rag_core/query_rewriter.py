from __future__ import annotations


def rewrite_query(query: str) -> dict:
    keywords = [token for token in query.replace("，", " ").replace(",", " ").split() if token]
    return {"original_query": query, "rewritten_query": query.strip(), "keywords": keywords}
