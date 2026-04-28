from typing import List, Dict
from app.rag.embedder import embedder
import numpy as np

def rerank(query: str, candidates: List[Dict], top_n: int = 3) -> List[Dict]:
    """对粗选结果做精细重排序"""
    if not candidates:
        return []

    query_vec = embedder.encode([query])[0]
    candidate_texts = [c["text"] for c in candidates]
    candidate_vecs = embedder.encode(candidate_texts)

    for i, c_vec in enumerate(candidate_vecs):
        similarity = np.dot(query_vec, c_vec) / (
            np.linalg.norm(query_vec) * np.linalg.norm(c_vec) + 1e-8
        )
        candidates[i]["rerank_score"] = round(float(similarity), 4)

    reranked = sorted(candidates, key=lambda x: x["rerank_score"], reverse=True)
    return reranked[:top_n]